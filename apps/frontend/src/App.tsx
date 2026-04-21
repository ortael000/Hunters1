import { useEffect, useState } from 'react';
import type { BattleApiResponse } from '@hunters1/shared';

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:3001';

export const App = () => {
  const [data, setData] = useState<BattleApiResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadBattle = async () => {
      try {
        const response = await fetch(`${API_URL}/api/battle`);
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        const body = (await response.json()) as BattleApiResponse;
        setData(body);
      } catch (fetchError) {
        setError(fetchError instanceof Error ? fetchError.message : 'Unknown error');
      }
    };

    void loadBattle();
  }, []);

  return (
    <main className="app">
      <h1>Hunters1 Turn-Based RPG Prototype</h1>
      {error && <p className="error">Failed to load battle: {error}</p>}
      {!error && !data && <p>Loading battle...</p>}
      {data && (
        <section>
          <p>{data.message}</p>
          <p>Turn: {data.battle.turn}</p>
          <ul>
            {data.battle.characters.map((character) => (
              <li key={character.id}>
                {character.name} ({character.team}) - {character.hp}/{character.maxHp} HP
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
};
