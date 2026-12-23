import React from 'react';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react-native';

import CodeSecoursScreen from '@/app/compte/code-secours';
import { authService } from '@/services/auth';
import { useRecoveryCodeStore } from '@/store/recoveryCode';
import { copier } from '@/utils/copier';

const mockReplace = jest.fn();

jest.mock('expo-router', () => ({ useRouter: () => ({ replace: mockReplace }) }));
jest.mock('@/services/auth', () => ({ authService: { newRecoveryCode: jest.fn() } }));
jest.mock('@/utils/copier', () => ({ copier: jest.fn() }));

describe('code de secours', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    act(() => useRecoveryCodeStore.getState().clear());
  });

  it('montre le code de l’inscription, puis l’oublie en quittant l’écran', () => {
    act(() => useRecoveryCodeStore.getState().show('ABCD-EFGH-JKMN'));
    const { unmount } = render(<CodeSecoursScreen />);

    expect(screen.getByTestId('recovery-code').props.children).toBe('ABCD-EFGH-JKMN');
    fireEvent.press(screen.getByTestId('recovery-done'));
    expect(mockReplace).toHaveBeenCalledWith('/(tabs)/search');

    unmount();
    expect(useRecoveryCodeStore.getState().code).toBeNull();
  });

  it('copie le code affiché', async () => {
    (copier as jest.Mock).mockResolvedValue(true);
    act(() => useRecoveryCodeStore.getState().show('ABCD-EFGH-JKMN'));
    render(<CodeSecoursScreen />);

    fireEvent.press(screen.getByTestId('recovery-copy'));
    await waitFor(() => expect(copier).toHaveBeenCalledWith('ABCD-EFGH-JKMN'));
  });

  it('en crée un nouveau contre le mot de passe', async () => {
    (authService.newRecoveryCode as jest.Mock).mockResolvedValue('WXYZ-2345-6789');
    render(<CodeSecoursScreen />);

    expect(screen.queryByTestId('recovery-code')).toBeNull();
    fireEvent.changeText(screen.getByTestId('recovery-password'), 'Sparring1');
    fireEvent.press(screen.getByTestId('recovery-create'));

    await waitFor(() =>
      expect(screen.getByTestId('recovery-code').props.children).toBe('WXYZ-2345-6789'),
    );
    expect(authService.newRecoveryCode).toHaveBeenCalledWith('Sparring1');
  });
});
