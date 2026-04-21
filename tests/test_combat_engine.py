import unittest

from src.combat_engine import combat_status, create_combat_state, process_player_turn


BASE_PAYLOAD = {
    "player_party": [
        {
            "id": "hero",
            "name": "Hero",
            "stats": {
                "hp": 120,
                "max_hp": 120,
                "mana": 30,
                "max_mana": 30,
                "attack": 18,
                "magic": 14,
                "resistance": 4,
                "dodge": 0.05,
                "accuracy": 0.95,
                "initiative": 20,
            },
            "skills": [
                {"id": "firebolt", "name": "Firebolt", "type": "single_target", "mana_cost": 5, "power": 1.5, "hit_chance": 0.9},
                {"id": "focus", "name": "Focus", "type": "self_buff", "mana_cost": 4, "stat": "attack", "amount": 5, "duration": 2},
                {"id": "mend", "name": "Mend", "type": "heal", "mana_cost": 6, "power": 1.2},
            ],
        }
    ],
    "enemies": [
        {
            "id": "slime",
            "name": "Slime",
            "stats": {"hp": 60, "max_hp": 60, "mana": 10, "attack": 8, "magic": 8, "resistance": 2, "initiative": 10},
            "skills": [],
        }
    ],
}


class TestCombatResolution(unittest.TestCase):
    def test_initiative_order_is_descending(self):
        state = create_combat_state(BASE_PAYLOAD, rng_seed=7)
        self.assertEqual(state["turn_order"][0], "hero")

    def test_skill_consumes_mana_and_logs_damage(self):
        state = create_combat_state(BASE_PAYLOAD, rng_seed=4)
        logs = process_player_turn(state, {"type": "skill", "skill_id": "firebolt", "target_id": "slime"})
        hero = next(p for p in state["participants"] if p["id"] == "hero")
        slime = next(p for p in state["participants"] if p["id"] == "slime")

        self.assertEqual(hero["mana"], 25)
        self.assertLess(slime["hp"], slime["max_hp"])
        self.assertTrue(any("Firebolt" in line for line in logs))

    def test_self_buff_and_heal_actions(self):
        state = create_combat_state(BASE_PAYLOAD, rng_seed=2)
        hero = next(p for p in state["participants"] if p["id"] == "hero")
        hero["hp"] = 60

        buff_logs = process_player_turn(state, {"type": "skill", "skill_id": "focus"})
        self.assertTrue(any("Focus" in line for line in buff_logs))
        self.assertGreater(hero["attack"], 18)

        heal_logs = process_player_turn(state, {"type": "skill", "skill_id": "mend"})
        self.assertTrue(any("heals" in line for line in heal_logs))
        self.assertGreater(hero["hp"], 60)

    def test_death_handling_and_victory_status(self):
        payload = dict(BASE_PAYLOAD)
        payload["enemies"] = [
            {
                "id": "bat",
                "name": "Bat",
                "stats": {"hp": 8, "max_hp": 8, "mana": 0, "attack": 1, "magic": 1, "resistance": 0, "initiative": 1},
                "skills": [],
            }
        ]
        state = create_combat_state(payload, rng_seed=3)
        logs = []
        for _ in range(3):
            logs.extend(process_player_turn(state, {"type": "basic_attack", "target_id": "bat"}))
            if combat_status(state) == "victory":
                break

        self.assertEqual(combat_status(state), "victory")
        self.assertTrue(any("defeated" in line for line in logs))


if __name__ == "__main__":
    unittest.main()
