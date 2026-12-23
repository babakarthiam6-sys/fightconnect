import React, { useCallback, useEffect, useState } from 'react';
import {
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { Link, useLocalSearchParams } from 'expo-router';
import { useToast } from 'react-native-toast-notifications';

import Button from '@/components/Button';
import Input from '@/components/Input';
import { COLORS, RADIUS, SPACING, TYPOGRAPHY } from '@/constants/theme';
import { useAuth } from '@/context/AuthContext';
import { useT } from '@/i18n';
import { authService } from '@/services/auth';
import type { AppError } from '@/types';
import {
  forgotSchema,
  resetSchema,
  validate,
  type FieldErrors,
  type ResetInput,
} from '@/utils/validation';

/**
 * Mot de passe oublié, en deux temps sur le même écran : l'email, puis le code
 * et le nouveau mot de passe.
 *
 * Le même champ accepte le code reçu par email et le code de secours : la
 * personne n'a pas à savoir lequel elle a, le serveur les reconnaît.
 */
export default function ForgotScreen() {
  const t = useT();
  const toast = useToast();
  const params = useLocalSearchParams<{ email?: string }>();
  const { resetPassword, isSubmitting, error, clearError } = useAuth();

  const [step, setStep] = useState<'email' | 'code'>('email');
  const [email, setEmail] = useState(typeof params.email === 'string' ? params.email : '');
  const [code, setCode] = useState('');
  const [password, setPassword] = useState('');
  const [notice, setNotice] = useState<string | null>(null);
  const [isSending, setIsSending] = useState(false);
  const [errors, setErrors] = useState<FieldErrors<ResetInput>>({});

  useEffect(() => {
    if (!error) return;
    toast.show(error.message, { type: 'danger' });
    clearError();
  }, [clearError, error, toast]);

  const send = useCallback(async () => {
    const result = validate(forgotSchema, { email }, t as never);
    setErrors(result.errors);
    if (!result.success || !result.data) return;

    setIsSending(true);
    try {
      const sent = await authService.forgotPassword(result.data.email);
      setNotice(t(sent ? 'oubli.envoye' : 'oubli.pasDeCourriel'));
      setStep('code');
    } catch (caught) {
      toast.show((caught as AppError).message, { type: 'danger' });
    } finally {
      setIsSending(false);
    }
  }, [email, t, toast]);

  const skipToCode = useCallback(() => {
    setNotice(null);
    setErrors({});
    setStep('code');
  }, []);

  const submit = useCallback(async () => {
    const result = validate(resetSchema, { email, code, password }, t as never);
    setErrors(result.errors);
    if (!result.success || !result.data) return;

    const success = await resetPassword(result.data);
    if (success) toast.show(t('oubli.reussi'), { type: 'success' });
  }, [code, email, password, resetPassword, t, toast]);

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
    >
      <ScrollView
        contentContainerStyle={styles.content}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        <Text style={styles.title}>{t('oubli.titre')}</Text>
        {step === 'email' ? <Text style={styles.subtitle}>{t('oubli.sousTitre')}</Text> : null}
        {notice ? (
          <View style={styles.notice} accessibilityRole="alert">
            <Text style={styles.noticeText}>{notice}</Text>
          </View>
        ) : null}

        <Input
          label={t('inscription.email')}
          value={email}
          onChangeText={setEmail}
          error={errors.email}
          placeholder={t('inscription.emailExemple')}
          keyboardType="email-address"
          autoCapitalize="none"
          autoComplete="email"
          textContentType="emailAddress"
          testID="forgot-email"
        />

        {step === 'email' ? (
          <>
            <Button
              label={t('oubli.envoyer')}
              onPress={send}
              loading={isSending}
              testID="forgot-send"
            />
            <Button
              label={t('oubli.jaiUnCode')}
              variant="ghost"
              onPress={skipToCode}
              style={styles.second}
              testID="forgot-have-code"
            />
          </>
        ) : (
          <>
            <Input
              label={t('oubli.code')}
              value={code}
              onChangeText={setCode}
              error={errors.code}
              hint={t('oubli.codeIndice')}
              placeholder={t('oubli.codeExemple')}
              autoCapitalize="characters"
              autoComplete="one-time-code"
              autoCorrect={false}
              testID="forgot-code"
            />
            <Input
              label={t('oubli.nouveau')}
              value={password}
              onChangeText={setPassword}
              error={errors.password}
              hint={t('inscription.indiceMotDePasse')}
              placeholder="••••••••"
              secure
              autoCapitalize="none"
              autoComplete="password-new"
              testID="forgot-password"
            />
            <Button
              label={t('oubli.valider')}
              onPress={submit}
              loading={isSubmitting}
              testID="forgot-submit"
            />
            <Button
              label={t('oubli.renvoyer')}
              variant="ghost"
              onPress={send}
              loading={isSending}
              style={styles.second}
              testID="forgot-resend"
            />
          </>
        )}

        <View style={styles.footer}>
          <Link href="/(auth)/login" style={styles.link}>
            {t('oubli.retour')}
          </Link>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { backgroundColor: COLORS.background, flex: 1 },
  content: { flexGrow: 1, justifyContent: 'center', padding: SPACING.xl },
  title: { ...TYPOGRAPHY.display, color: COLORS.text, marginBottom: SPACING.xs },
  subtitle: { ...TYPOGRAPHY.body, color: COLORS.textMuted, marginBottom: SPACING.xl },
  notice: {
    backgroundColor: COLORS.surface,
    borderColor: COLORS.primary,
    borderRadius: RADIUS.lg,
    borderWidth: 1,
    marginBottom: SPACING.xl,
    marginTop: SPACING.md,
    padding: SPACING.lg,
  },
  noticeText: { ...TYPOGRAPHY.body, color: COLORS.text, lineHeight: 21 },
  second: { marginTop: SPACING.md },
  footer: { alignItems: 'center', marginTop: SPACING.xl },
  link: { ...TYPOGRAPHY.body, color: COLORS.primary, fontWeight: '600', padding: SPACING.md },
});
