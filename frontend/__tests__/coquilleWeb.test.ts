/** @jest-environment node */
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const RACINE = join(__dirname, '..');
const PUBLIC = join(RACINE, 'public');

/** Page minimale telle qu'Expo la génère. */
const PAGE = `<!DOCTYPE html>
<html lang="en">
  <head>
    <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no" />
    <title>FightConnect</title>
  </head>
  <body><div id="root"></div></body>
</html>`;

function habiller(page: string): string {
  const fichier = join(mkdtempSync(join(tmpdir(), 'coquille-')), 'index.html');
  writeFileSync(fichier, page, 'utf8');
  execFileSync('node', [join(RACINE, 'scripts/theme-web-shell.mjs'), fichier]);
  return readFileSync(fichier, 'utf8');
}

/** Largeur et hauteur lues dans l'en-tête du PNG, sans dépendance. */
function dimensions(chemin: string): string {
  const octets = readFileSync(join(PUBLIC, chemin));
  expect(octets.subarray(1, 4).toString()).toBe('PNG');
  return `${octets.readUInt32BE(16)}x${octets.readUInt32BE(20)}`;
}

describe('application web installable', () => {
  it('annonce le manifeste et l’icône de l’écran d’accueil', () => {
    const page = habiller(PAGE);

    expect(page).toContain('<link rel="manifest" href="/manifest.webmanifest" />');
    expect(page).toContain('<link rel="apple-touch-icon" href="/apple-touch-icon.png" />');
  });

  it('réserve la place de l’encoche une fois installée sur iPhone', () => {
    // La barre d'état est translucide : sans « cover », l'iPhone renvoie des
    // marges nulles et le titre passe sous l'heure et la batterie.
    expect(habiller(PAGE)).toMatch(/name="viewport" content="[^"]*viewport-fit=cover"/);
  });

  it('s’arrête si Expo cesse de poser la balise viewport', () => {
    expect(() => habiller(PAGE.replace(/<meta name="viewport"[^>]*>/, ''))).toThrow();
  });

  it('déclare des icônes qui existent, à la taille annoncée', () => {
    const manifeste = JSON.parse(readFileSync(join(PUBLIC, 'manifest.webmanifest'), 'utf8'));

    expect(manifeste.display).toBe('standalone');
    expect(manifeste.start_url).toBe('/');
    // Chrome n'offre l'installation qu'avec ces deux tailles.
    expect(manifeste.icons.map((icone: { sizes: string }) => icone.sizes)).toEqual([
      '192x192',
      '512x512',
    ]);
    for (const icone of manifeste.icons) expect(dimensions(icone.src)).toBe(icone.sizes);
    expect(dimensions('apple-touch-icon.png')).toBe('180x180');
  });
});
