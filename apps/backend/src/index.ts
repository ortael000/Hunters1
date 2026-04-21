import cors from 'cors';
import express from 'express';
import { PrismaClient } from '@prisma/client';
import type { BattleApiResponse, BattleState, Character } from '@hunters1/shared';

const prisma = new PrismaClient();
const app = express();
const port = Number(process.env.PORT ?? 3001);

app.use(cors());
app.use(express.json());

const mapBattleState = (battle: {
  id: string;
  turn: number;
  characters: Character[];
}): BattleState => {
  const currentActorId = battle.characters[0]?.id ?? '';
  return {
    id: battle.id,
    turn: battle.turn,
    currentActorId,
    characters: battle.characters
  };
};

app.get('/health', (_req, res) => {
  res.json({ status: 'ok' });
});

app.get('/api/battle', async (_req, res) => {
  const battle = await prisma.battle.findFirst({
    include: { characters: true },
    orderBy: { createdAt: 'desc' }
  });

  if (!battle) {
    const response: BattleApiResponse = {
      battle: {
        id: '',
        turn: 0,
        currentActorId: '',
        characters: []
      },
      message: 'No battle found. Seed one with Prisma Studio or API extension.'
    };
    res.json(response);
    return;
  }

  const response: BattleApiResponse = {
    battle: mapBattleState({ ...battle, characters: battle.characters as Character[] }),
    message: 'Battle loaded.'
  };
  res.json(response);
});

app.listen(port, () => {
  console.log(`Backend running at http://localhost:${port}`);
});
