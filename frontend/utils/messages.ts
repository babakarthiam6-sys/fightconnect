import type { Message } from '@/types';

/**
 * Réunit ce qui est affiché et ce que rend le serveur, sans doublon.
 *
 * Le fil temps réel ne rejoue pas ce qui a été écrit pendant une coupure :
 * l'historique le comble. À l'inverse, un message peut arriver en direct
 * pendant que l'historique se charge ; remplacer la liste l'effacerait.
 *
 * Rend la liste d'origine quand elle contient déjà tout : l'écran ne se
 * redessine pas, et la conversation ne défile pas sous le pouce du lecteur.
 */
export function fusionnerMessages(affiches: Message[], historique: Message[]): Message[] {
  const connus = new Set(affiches.map((message) => message.id));
  const manquants = historique.filter((message) => !connus.has(message.id));
  if (manquants.length === 0) return affiches;

  return [...affiches, ...manquants].sort((a, b) => instant(a) - instant(b));
}

/** Un message sans date vient d'être envoyé : il reste en bas. */
function instant(message: Message): number {
  return message.createdAt ? Date.parse(message.createdAt) : Number.MAX_SAFE_INTEGER;
}
