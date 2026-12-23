import { create } from 'zustand';

interface RecoveryCodeStore {
  /**
   * Code de secours tout juste créé, en attente d'être montré.
   *
   * En mémoire seulement : écrit sur l'appareil, il donnerait le compte à qui
   * tient le téléphone.
   */
  code: string | null;
  show: (code: string) => void;
  clear: () => void;
}

export const useRecoveryCodeStore = create<RecoveryCodeStore>((set) => ({
  code: null,
  show: (code) => set({ code }),
  clear: () => set({ code: null }),
}));
