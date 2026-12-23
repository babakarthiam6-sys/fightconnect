import { Platform, Share } from 'react-native';

/**
 * Met un texte à l'abri : presse-papiers sur le web, feuille de partage sur
 * téléphone (elle contient « Copier », Notes et Messages).
 *
 * Renvoie `false` quand rien n'a marché : l'écran invite alors à sélectionner
 * le texte à la main, au lieu d'annoncer une copie qui n'a pas eu lieu.
 */
export async function copier(texte: string): Promise<boolean> {
  try {
    if (Platform.OS === 'web') {
      await navigator.clipboard.writeText(texte);
      return true;
    }
    const resultat = await Share.share({ message: texte });
    return resultat.action === Share.sharedAction;
  } catch {
    return false;
  }
}
