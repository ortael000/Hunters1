export type Team = 'heroes' | 'monsters';

export interface Character {
  id: string;
  name: string;
  team: Team;
  hp: number;
  maxHp: number;
  attack: number;
  defense: number;
  speed: number;
}

export interface BattleState {
  id: string;
  turn: number;
  currentActorId: string;
  characters: Character[];
  winnerTeam?: Team;
}

export interface AttackAction {
  type: 'attack';
  actorId: string;
  targetId: string;
}

export type BattleAction = AttackAction;

export interface BattleApiResponse {
  battle: BattleState;
  message: string;
}
