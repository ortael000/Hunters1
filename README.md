# Hunters1 - RPG Combat Backend

First-pass turn-based combat engine for a JRPG/Pokémon-like server-authoritative combat flow.

## Features

- Persistent combat sessions in SQLite (`combat_sessions` table)
- Initiative-based turn ordering
- Action mana costs
- Supported action types:
  - basic attack
  - single-target skill
  - self-buff
  - heal
- Hit chance, dodge, damage/resistance, death handling
- Turn-by-turn combat log entries
- Endpoints:
  - `POST /combat/start`
  - `GET /combat/:id`
  - `POST /combat/:id/action`

## Run

```bash
python -m src.server
```

Server defaults to port `8080`.

## API examples

### Start combat

`POST /combat/start`

```json
{
  "player_party": [
    {
      "id": "hero",
      "name": "Hero",
      "stats": { "hp": 120, "mana": 30, "attack": 18, "initiative": 20 },
      "skills": [
        { "id": "firebolt", "name": "Firebolt", "type": "single_target", "mana_cost": 5, "power": 1.5 },
        { "id": "focus", "name": "Focus", "type": "self_buff", "mana_cost": 4, "stat": "attack", "amount": 5, "duration": 2 },
        { "id": "mend", "name": "Mend", "type": "heal", "mana_cost": 6, "power": 1.2 }
      ]
    }
  ],
  "enemies": [
    {
      "id": "slime",
      "name": "Slime",
      "stats": { "hp": 60, "mana": 10, "attack": 8, "initiative": 10 },
      "skills": []
    }
  ]
}
```

### Submit player action

`POST /combat/1/action`

```json
{ "type": "skill", "skill_id": "firebolt", "target_id": "slime" }
```

## Tests

```bash
python -m unittest discover -s tests -v
```
