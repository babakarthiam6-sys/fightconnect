import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  SafeAreaView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { useLocalSearchParams, useNavigation } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useToast } from 'react-native-toast-notifications';

import EmptyState from '@/components/EmptyState';
import ErrorView from '@/components/ErrorView';
import LoadingSpinner from '@/components/LoadingSpinner';
import { COLORS, RADIUS, SPACING, TYPOGRAPHY } from '@/constants/theme';
import { useT } from '@/i18n';
import { useAuth } from '@/context/AuthContext';
import { useChatSocket } from '@/hooks/useChatSocket';
import { chatService } from '@/services/chat';
import { partnerService } from '@/services/partner';
import SecuriteSheet from '@/components/SecuriteSheet';
import { formatTime, formatUserName } from '@/utils/formatting';
import { fusionnerMessages } from '@/utils/messages';
import type { AppError, Message } from '@/types';

const RATTRAPAGE_MS = 20_000;

export default function ConversationScreen() {
  const t = useT();
  const { id } = useLocalSearchParams<{ id: string }>();
  const [nomDeLAutre, setNomDeLAutre] = useState('');
  const [securiteOuverte, setSecuriteOuverte] = useState(false);
  const navigation = useNavigation();
  const toast = useToast();
  const { user } = useAuth();

  const listRef = useRef<FlatList<Message>>(null);

  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<AppError | null>(null);

  const receive = useCallback((message: Message) => {
    // Le serveur renvoie aussi à l'expéditeur ce qu'il vient d'envoyer : on
    // écarte les doublons plutôt que d'afficher deux fois la même bulle.
    setMessages((previous) =>
      previous.some((item) => item.id === message.id) ? previous : [...previous, message],
    );
  }, []);

  const blocked = useCallback(
    (text: string) => toast.show(text, { type: 'warning', duration: 6000 }),
    [toast],
  );

  /** Rattrape les messages manqués, sans toucher à l'écran si tout est déjà là. */
  const rattraper = useCallback(async () => {
    if (!id) return;
    try {
      const history = await chatService.history(id);
      setMessages((previous) => fusionnerMessages(previous, history));
    } catch {
      // Silencieux : le bandeau « reconnexion » dit déjà ce qui se passe, et le
      // prochain passage réessaiera.
    }
  }, [id]);

  const { isConnected, send } = useChatSocket({
    onMessage: receive,
    onBlocked: blocked,
    onReconnect: rattraper,
  });

  // Filet de sécurité : si l'hébergeur fait tourner plusieurs copies de l'API,
  // les deux interlocuteurs peuvent être reliés à deux copies différentes, qui
  // ne se transmettent pas les messages en direct.
  useEffect(() => {
    const minuteur = setInterval(() => void rattraper(), RATTRAPAGE_MS);
    return () => clearInterval(minuteur);
  }, [rattraper]);

  const load = useCallback(async () => {
    if (!id) return;
    try {
      setError(null);
      const [history, partner] = await Promise.all([
        chatService.history(id),
        partnerService.detail(id).catch(() => null),
      ]);
      setMessages(history);
      if (partner) {
        const nom = formatUserName(partner);
        setNomDeLAutre(nom);
        // C'est dans la conversation que l'abus se produit : le geste pour le
        // signaler doit être à portée de pouce, dans la barre de titre.
        navigation.setOptions({
          title: nom,
          headerRight: () => (
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={t('securite.signalerCette', { nom })}
              onPress={() => setSecuriteOuverte(true)}
              hitSlop={12}
              style={styles.signaler}
              testID="chat-report"
            >
              <Ionicons name="ellipsis-horizontal" size={20} color={COLORS.textMuted} />
            </Pressable>
          ),
        });
      }
    } catch (caught) {
      setError(caught as AppError);
    } finally {
      setIsLoading(false);
    }
  }, [t, id, navigation]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    if (messages.length > 0) listRef.current?.scrollToEnd({ animated: true });
  }, [messages.length]);

  const submit = useCallback(() => {
    const content = draft.trim();
    if (!content || !id) return;

    if (!send(id, content)) {
      toast.show(t('discussion.nonEnvoye'), { type: 'danger' });
      return;
    }
    setDraft('');
  }, [t, draft, id, send, toast]);

  const mine = useMemo(() => user?.id ?? '', [user]);

  if (isLoading) return <LoadingSpinner fullScreen label={t('discussion.chargementFil')} />;
  if (error) return <ErrorView error={error} onRetry={load} />;

  return (
    <SafeAreaView style={styles.safe}>
      <KeyboardAvoidingView
        style={styles.flex}
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        keyboardVerticalOffset={90}
      >
        {!isConnected ? (
          <View style={styles.bandeau}>
            <Ionicons name="cloud-offline-outline" size={14} color={COLORS.warning} />
            <Text style={styles.bandeauTexte}>{t('discussion.reconnexion')}</Text>
          </View>
        ) : null}

        <FlatList
          ref={listRef}
          data={messages}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => {
            const isMine = item.senderId === mine;
            return (
              <View style={[styles.bulle, isMine ? styles.bulleMienne : styles.bulleAutre]}>
                <Text style={isMine ? styles.texteMien : styles.texteAutre}>{item.content}</Text>
                <Text style={isMine ? styles.heureMienne : styles.heureAutre}>
                  {formatTime(item.createdAt)}
                </Text>
              </View>
            );
          }}
          contentContainerStyle={styles.list}
          showsVerticalScrollIndicator={false}
          ListEmptyComponent={
            <EmptyState
              icon="chatbubble-outline"
              title={t('discussion.rienEncore')}
              message={t('discussion.direBonjour')}
            />
          }
        />

        <View style={styles.composeur}>
          <TextInput
            value={draft}
            onChangeText={setDraft}
            placeholder={t('discussion.placeholder')}
            placeholderTextColor={COLORS.textMuted}
            style={styles.champ}
            multiline
            maxLength={1000}
            onSubmitEditing={submit}
            testID="chat-input"
          />
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={t('discussion.envoyer')}
            onPress={submit}
            disabled={draft.trim().length === 0}
            style={({ pressed }) => [
              styles.envoyer,
              draft.trim().length === 0 && styles.envoyerInactif,
              pressed && styles.pressed,
            ]}
          >
            <Ionicons name="send" size={19} color={COLORS.textInverse} />
          </Pressable>
        </View>
      </KeyboardAvoidingView>

      <SecuriteSheet
        visible={securiteOuverte}
        onClose={() => setSecuriteOuverte(false)}
        userId={id ?? ''}
        nom={nomDeLAutre}
        onBlocked={() => navigation.goBack()}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  // Sur le web, la barre de titre colle son bouton au bord de l'écran.
  signaler: { marginRight: Platform.OS === 'web' ? SPACING.lg : 0 },
  safe: { backgroundColor: COLORS.background, flex: 1 },
  flex: { flex: 1 },
  bandeau: {
    alignItems: 'center',
    backgroundColor: COLORS.warningSoft,
    flexDirection: 'row',
    gap: SPACING.xs,
    justifyContent: 'center',
    paddingVertical: SPACING.sm,
  },
  bandeauTexte: { ...TYPOGRAPHY.caption, color: COLORS.warning },
  list: { flexGrow: 1, gap: SPACING.sm, padding: SPACING.lg },
  bulle: {
    borderRadius: RADIUS.lg,
    maxWidth: '82%',
    paddingHorizontal: SPACING.md,
    paddingVertical: SPACING.sm,
  },
  bulleMienne: { alignSelf: 'flex-end', backgroundColor: COLORS.primary },
  bulleAutre: {
    alignSelf: 'flex-start',
    backgroundColor: COLORS.surface,
    borderColor: COLORS.border,
    borderWidth: 1,
  },
  texteMien: { ...TYPOGRAPHY.body, color: COLORS.textInverse, fontSize: 15 },
  texteAutre: { ...TYPOGRAPHY.body, color: COLORS.text, fontSize: 15 },
  heureMienne: {
    ...TYPOGRAPHY.caption,
    alignSelf: 'flex-end',
    color: COLORS.textInverse,
    fontSize: 10,
    opacity: 0.8,
  },
  heureAutre: { ...TYPOGRAPHY.caption, alignSelf: 'flex-end', color: COLORS.textMuted, fontSize: 10 },
  composeur: {
    alignItems: 'flex-end',
    borderTopColor: COLORS.border,
    borderTopWidth: 1,
    flexDirection: 'row',
    gap: SPACING.sm,
    padding: SPACING.md,
  },
  champ: {
    ...TYPOGRAPHY.body,
    backgroundColor: COLORS.surfaceRaised,
    borderColor: COLORS.border,
    borderRadius: RADIUS.xl,
    borderWidth: 1,
    color: COLORS.text,
    flex: 1,
    fontSize: 15,
    maxHeight: 120,
    minHeight: 46,
    paddingHorizontal: SPACING.lg,
    paddingVertical: SPACING.md,
  },
  envoyer: {
    alignItems: 'center',
    backgroundColor: COLORS.primary,
    borderRadius: RADIUS.pill,
    height: 46,
    justifyContent: 'center',
    width: 46,
  },
  envoyerInactif: { backgroundColor: COLORS.disabled },
  pressed: { opacity: 0.85 },
});
