import React from 'react';
import { fireEvent, render, screen, waitFor } from '@testing-library/react-native';

import ForgotScreen from '@/app/(auth)/forgot';
import { useAuth } from '@/context/AuthContext';
import { authService } from '@/services/auth';

jest.mock('expo-router', () => {
  const React = require('react');
  const { Text } = require('react-native');
  return {
    Link: ({ children }: { children: React.ReactNode }) => React.createElement(Text, null, children),
    useLocalSearchParams: () => ({ email: 'jean@exemple.com' }),
  };
});
jest.mock('@/context/AuthContext', () => ({ useAuth: jest.fn() }));
jest.mock('@/services/auth', () => ({ authService: { forgotPassword: jest.fn() } }));

const resetPassword = jest.fn();
const forgotPassword = authService.forgotPassword as jest.Mock;

describe('mot de passe oublié', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    resetPassword.mockResolvedValue(true);
    (useAuth as jest.Mock).mockReturnValue({
      resetPassword,
      isSubmitting: false,
      error: null,
      clearError: jest.fn(),
    });
  });

  it('reprend l’email déjà tapé à la connexion et demande un code', async () => {
    forgotPassword.mockResolvedValue(true);
    render(<ForgotScreen />);

    fireEvent.press(screen.getByTestId('forgot-send'));

    await waitFor(() => expect(screen.getByTestId('forgot-code')).toBeTruthy());
    expect(forgotPassword).toHaveBeenCalledWith('jean@exemple.com');
    expect(screen.getByText(/un code vient de partir/)).toBeTruthy();
  });

  it('ne promet pas d’email quand le serveur ne sait pas en envoyer', async () => {
    forgotPassword.mockResolvedValue(false);
    render(<ForgotScreen />);

    fireEvent.press(screen.getByTestId('forgot-send'));

    await waitFor(() => expect(screen.getByText(/Utilisez le code de secours/)).toBeTruthy());
    expect(screen.queryByText(/un code vient de partir/)).toBeNull();
  });

  it('accepte un code de secours recopié sans tirets et en minuscules', async () => {
    render(<ForgotScreen />);

    fireEvent.press(screen.getByTestId('forgot-have-code'));
    fireEvent.changeText(screen.getByTestId('forgot-code'), 'abcd efgh jkmn');
    fireEvent.changeText(screen.getByTestId('forgot-password'), 'Nouveau22');
    fireEvent.press(screen.getByTestId('forgot-submit'));

    await waitFor(() =>
      expect(resetPassword).toHaveBeenCalledWith({
        email: 'jean@exemple.com',
        code: 'ABCDEFGHJKMN',
        password: 'Nouveau22',
      }),
    );
    expect(forgotPassword).not.toHaveBeenCalled();
  });

  it('refuse un code trop court et un mot de passe faible sans appeler le serveur', async () => {
    render(<ForgotScreen />);

    fireEvent.press(screen.getByTestId('forgot-have-code'));
    fireEvent.changeText(screen.getByTestId('forgot-code'), '1234');
    fireEvent.changeText(screen.getByTestId('forgot-password'), 'court');
    fireEvent.press(screen.getByTestId('forgot-submit'));

    await waitFor(() => expect(screen.getByText(/Entrez les 6 chiffres/)).toBeTruthy());
    expect(resetPassword).not.toHaveBeenCalled();
  });
});
