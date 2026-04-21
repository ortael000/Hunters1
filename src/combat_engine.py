import random
from typing import Any, Dict, List, Optional, Tuple


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def create_combat_state(payload: Dict[str, Any], rng_seed: Optional[int] = None) -> Dict[str, Any]:
    rng = random.Random(rng_seed)
    participants = []

    for entity in payload.get("player_party", []):
        participants.append(_normalize_entity(entity, "player"))
    for entity in payload.get("enemies", []):
        participants.append(_normalize_entity(entity, "enemy"))

    state = {
        "participants": participants,
        "round": 1,
        "turn_order": [],
        "turn_index": 0,
        "combat_log": [],
        "rng_seed": rng.randint(1, 10_000_000),
    }
    _refresh_turn_order(state)
    return state


def _normalize_entity(entity: Dict[str, Any], team: str) -> Dict[str, Any]:
    stats = entity.get("stats", {})
    return {
        "id": entity["id"],
        "name": entity.get("name", entity["id"]),
        "team": team,
        "hp": stats.get("hp", 100),
        "max_hp": stats.get("max_hp", stats.get("hp", 100)),
        "mana": stats.get("mana", 25),
        "max_mana": stats.get("max_mana", stats.get("mana", 25)),
        "attack": stats.get("attack", 10),
        "magic": stats.get("magic", 10),
        "resistance": stats.get("resistance", 5),
        "dodge": stats.get("dodge", 0.05),
        "accuracy": stats.get("accuracy", 0.9),
        "initiative": stats.get("initiative", 10),
        "skills": entity.get("skills", []),
        "buffs": [],
        "alive": True,
    }


def _refresh_turn_order(state: Dict[str, Any]) -> None:
    alive = [p for p in state["participants"] if p["alive"]]
    alive.sort(key=lambda p: p["initiative"], reverse=True)
    state["turn_order"] = [p["id"] for p in alive]
    state["turn_index"] = 0


def _get_entity(state: Dict[str, Any], entity_id: str) -> Dict[str, Any]:
    for p in state["participants"]:
        if p["id"] == entity_id:
            return p
    raise ValueError(f"Unknown entity {entity_id}")


def _roll_hit(attacker: Dict[str, Any], defender: Dict[str, Any], rng: random.Random, base_hit: float) -> bool:
    hit_chance = _clamp(int((base_hit + attacker["accuracy"] - defender["dodge"]) * 100), 5, 95) / 100
    return rng.random() <= hit_chance


def _damage(attacker: Dict[str, Any], defender: Dict[str, Any], power: float, magical: bool = False) -> int:
    source = attacker["magic"] if magical else attacker["attack"]
    reduced = source * power - defender["resistance"]
    return max(1, int(reduced))


def _apply_damage(target: Dict[str, Any], amount: int) -> Tuple[int, bool]:
    target["hp"] = max(0, target["hp"] - amount)
    if target["hp"] == 0:
        target["alive"] = False
        return amount, True
    return amount, False


def _apply_buffs(entity: Dict[str, Any], logs: List[str]) -> None:
    updated = []
    for buff in entity["buffs"]:
        buff["remaining_turns"] -= 1
        if buff["remaining_turns"] <= 0:
            entity[buff["stat"]] -= buff["amount"]
            logs.append(f"{entity['name']}'s {buff['name']} wore off.")
        else:
            updated.append(buff)
    entity["buffs"] = updated


def _living_team(state: Dict[str, Any], team: str) -> List[Dict[str, Any]]:
    return [p for p in state["participants"] if p["team"] == team and p["alive"]]


def combat_status(state: Dict[str, Any]) -> str:
    if not _living_team(state, "enemy"):
        return "victory"
    if not _living_team(state, "player"):
        return "defeat"
    return "active"


def _resolve_action(state: Dict[str, Any], actor: Dict[str, Any], action: Dict[str, Any], rng: random.Random, logs: List[str]) -> None:
    if not actor["alive"]:
        return

    action_type = action.get("type", "basic_attack")
    if action_type == "basic_attack":
        target = _get_entity(state, action["target_id"])
        if not target["alive"]:
            logs.append(f"{actor['name']} has no valid target.")
            return
        if not _roll_hit(actor, target, rng, 0.9):
            logs.append(f"{actor['name']} attacks {target['name']} but misses.")
            return
        dmg = _damage(actor, target, power=1.0)
        _, died = _apply_damage(target, dmg)
        logs.append(f"{actor['name']} hits {target['name']} for {dmg} damage.")
        if died:
            logs.append(f"{target['name']} was defeated.")
        return

    skill = next((s for s in actor["skills"] if s["id"] == action.get("skill_id")), None)
    if not skill:
        logs.append(f"{actor['name']} tried an unknown skill.")
        return

    mana_cost = int(skill.get("mana_cost", 0))
    if actor["mana"] < mana_cost:
        logs.append(f"{actor['name']} does not have enough mana for {skill['name']}.")
        return

    actor["mana"] -= mana_cost
    skill_type = skill["type"]
    if skill_type == "single_target":
        target = _get_entity(state, action["target_id"])
        if not target["alive"]:
            logs.append(f"{actor['name']}'s {skill['name']} has no valid target.")
            return
        if not _roll_hit(actor, target, rng, skill.get("hit_chance", 0.9)):
            logs.append(f"{actor['name']} casts {skill['name']} but misses {target['name']}.")
            return
        dmg = _damage(actor, target, skill.get("power", 1.0), magical=True)
        _, died = _apply_damage(target, dmg)
        logs.append(f"{actor['name']} uses {skill['name']} on {target['name']} for {dmg} damage.")
        if died:
            logs.append(f"{target['name']} was defeated.")
    elif skill_type == "self_buff":
        stat = skill.get("stat", "attack")
        amount = int(skill.get("amount", 1))
        duration = int(skill.get("duration", 2))
        actor[stat] += amount
        actor["buffs"].append(
            {
                "name": skill["name"],
                "stat": stat,
                "amount": amount,
                "remaining_turns": duration,
            }
        )
        logs.append(f"{actor['name']} uses {skill['name']} and gains +{amount} {stat} for {duration} turns.")
    elif skill_type == "heal":
        target = actor
        heal_amt = int(actor["magic"] * skill.get("power", 1.0))
        old_hp = target["hp"]
        target["hp"] = min(target["max_hp"], target["hp"] + heal_amt)
        logs.append(f"{actor['name']} uses {skill['name']} and heals {target['hp'] - old_hp} HP.")


def _enemy_action(state: Dict[str, Any], enemy: Dict[str, Any]) -> Dict[str, Any]:
    players = _living_team(state, "player")
    if not players:
        return {"type": "basic_attack", "target_id": enemy["id"]}
    low_hp = enemy["hp"] / max(1, enemy["max_hp"]) < 0.4
    heal_skill = next((s for s in enemy["skills"] if s["type"] == "heal"), None)
    if low_hp and heal_skill and enemy["mana"] >= heal_skill.get("mana_cost", 0):
        return {"type": "skill", "skill_id": heal_skill["id"]}
    buff_skill = next((s for s in enemy["skills"] if s["type"] == "self_buff"), None)
    if buff_skill and enemy["mana"] >= buff_skill.get("mana_cost", 0) and not enemy["buffs"]:
        return {"type": "skill", "skill_id": buff_skill["id"]}
    target = min(players, key=lambda p: p["hp"])
    single = next((s for s in enemy["skills"] if s["type"] == "single_target" and enemy["mana"] >= s.get("mana_cost", 0)), None)
    if single:
        return {"type": "skill", "skill_id": single["id"], "target_id": target["id"]}
    return {"type": "basic_attack", "target_id": target["id"]}


def process_player_turn(state: Dict[str, Any], player_action: Dict[str, Any]) -> List[str]:
    logs: List[str] = []
    rng = random.Random(state["rng_seed"] + state["round"] + state["turn_index"])

    if combat_status(state) != "active":
        return ["Combat has ended."]

    turn_order = [_get_entity(state, entity_id) for entity_id in state["turn_order"]]
    living_turn_order = [e for e in turn_order if e["alive"]]

    if not living_turn_order:
        _refresh_turn_order(state)
        living_turn_order = [_get_entity(state, entity_id) for entity_id in state["turn_order"]]

    actor = living_turn_order[0]
    if actor["team"] != "player":
        return ["It is not a player turn."]

    _apply_buffs(actor, logs)
    _resolve_action(state, actor, player_action, rng, logs)

    if combat_status(state) != "active":
        state["combat_log"].extend(logs)
        return logs

    for enemy in _living_team(state, "enemy"):
        _apply_buffs(enemy, logs)
        ai_action = _enemy_action(state, enemy)
        _resolve_action(state, enemy, ai_action, rng, logs)
        if combat_status(state) != "active":
            break

    state["round"] += 1
    _refresh_turn_order(state)
    state["combat_log"].extend(logs)
    return logs
