import React, { useCallback, useEffect, useState } from 'react';
import { SafeAreaView, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { useToast } from 'react-native-toast-notifications';

import Button from '@/components/Button';
import Input from '@/components/Input';
import { COLORS, RADIUS, SPACING, TYPOGRAPHY } from '@/constants/theme';
import { useT } from '@/i18n';
import { authService } from '@/services/auth';
import { useRecoveryCodeStore } from '@/store/recoveryCode';
import type { AppError } from '@/types';
import { copier } from '@/utils/copier';

/**
 * Code de secours : montré une fois à l'inscription, remplaçable ensuite.
 *
 * Le serveur n'en garde qu'une empreinte ; personne, pas même nous, ne peut le
 * réafficher. D'où l'autre moitié de l'écran, qui en crée un nouveau.
 */
export default function CodeSecoursScreen() {
  const t = useT();
  const router = useRouter();
  const toast = useToast();
  const code = useRecoveryCodeStore((state) => state.code);
  const show = useRecoveryCodeStore((state) => state.show);
  const clear = useRecoveryCodeStore((state) => state.clear);

  const [password, setPassword] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Quitter l'écran, par le bouton ou par le geste de retour, l'oublie.
  useEffect(() => () => clear(), [clear]);

  const copy = useCallback(async () => {
    if (!code) return;
    const done = await copier(code);
    toast.show(t(done ? 'secours.copie' : 'secours.selectionnez'), {
      type: done ? 'success' : 'warning',
    });
  }, [code, t, toast]);

  const create = useCallback(async () => {
    if (!password) return;
    setIsSubmitting(true);
    try {
      show(await authService.newRecoveryCode(password));
      setPassword('');
    } catch (caught) {
      toast.show((caught as AppError).message, { type: 'danger' });
    } finally {
      setIsSubmitting(false);
    }
  }, [password, show, toast]);

  return (
    <SafeAreaView style={styles.safe}>
      <ScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled">
        {code ? (
          <>
            <Text style={styles.text}>{t('secours.pourquoi')}</Text>
            <View style={styles.box}>
              <Text
                style={styles.code}
                selectable
                adjustsFontSizeToFit
                numberOfLines={1}
                testID="recovery-code"
              >
                {code}
              </Text>
            </View>
            <Button label={t('secours.copier')} onPress={copy} testID="recovery-copy" />
            <Button
              label={t('secours.garde')}
              variant="outline"
              onPress={() => router.replace('/(tabs)/search')}
              style={styles.second}
              testID="recovery-done"
            />
          </>
        ) : (
          <>
            <Text style={styles.text}>{t('secours.nouveauTexte')}</Text>
            <Input
              label={t('suppression.confirmer')}
              value={password}
              onChangeText={setPassword}
              secure
              autoCapitalize="none"
              autoComplete="password"
              testID="recovery-password"
            />
            <Button
              label={t('secours.creer')}
              onPress={create}
              loading={isSubmitting}
              disabled={!password}
              testID="recovery-create"
            />
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { backgroundColor: COLORS.background, flex: 1 },
  content: { padding: SPACING.lg, paddingBottom: SPACING.xxl },
  text: { ...TYPOGRAPHY.body, color: COLORS.text, lineHeight: 22, marginBottom: SPACING.lg },
  box: {
    alignItems: 'center',
    backgroundColor: COLORS.surface,
    borderColor: COLORS.primary,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    marginBottom: SPACING.lg,
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.xl,
  },
  code: { color: COLORS.text, fontSize: 28, fontWeight: '700', letterSpacing: 2 },
  second: { marginTop: SPACING.md },
});
