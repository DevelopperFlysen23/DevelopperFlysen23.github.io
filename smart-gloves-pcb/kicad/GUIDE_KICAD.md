# Guide KiCad — Smart Gloves PCB (LSR)

## Génération des fichiers

Les fichiers `.kicad_sch` et `.kicad_pcb` sont générés par un script Python.
Les régénérer à chaque modification du script :

```
python kicad\tools\generate_kicad.py
```

Le script lit les empreintes dans `kicad\fp\*.kicad_mod` (officielles KiCad)
et les intègre dans le fichier PCB avec les nets assignés.

## Ouverture du projet

1. Installer **KiCad 8.x** (formats des fichiers : version `20231120` schéma / `20240108` PCB).
2. Menu **File → Open Project** → `kicad\smart-gloves.kicad_pro`.
3. La carte 60×40 mm s'ouvre avec les 33 composants placés et les 27 nets assignés
   (zones de cuivre GND sur F.Cu et B.Cu incluses).

## Flow de routage

Le schéma est câblé par **labels de net posés sur les pointes de pins** (pas de fils) :
toute la connectivité est déjà définie. Pour router :

1. **Ouvrir le PCB** : bouton *Open PCB Editor* dans la fenêtre de projet.
2. **Update PCB from Schematic** : bouton *Update PCB from Schematic* (icône flèches rouges)
   → *Update Board*. Vérifier que tout est synchronisé (aucun changement attendu,
   la génération a déjà intégré les empreintes et les nets).
3. **Router manuellement** (`Route → Interactive Router`) en respectant :
   - Largeur piste : 0,25 mm (alim 3V3/VBAT), 0,2 mm minimum (signal).
   - Clearance minimale : 0,2 mm.
   - Couches F.Cu + B.Cu, vias 0,6/0,3 mm.
   - Zones GND déjà présentes : les plans se rempliront après routing (clavier `B`).
4. **Vérifier les zones** : la zone GND ne doit pas laisser d'îlots flottants
   (`Zones → Fill All Zones`, puis inspecter).

## DRC

`Inspect → Design Rules Checker` :
- **Unconnected items** : seuls les pads volontairement sans net sont acceptés
  (GPIO ESP32 inutilisés, TEMP TP4056, D+/D−/SBU + trous de montage USB-C, 2e pôle SW1).
- **Clearance / width / drill** : corriger les violations si présentes.
- Ne pas oublier de relancer le DRC après le remplissage des zones.

## Génération des fichiers de fabrication (JLCPCB)

`File → Plot` :
- **F.Cu, B.Cu** → Gerber.
- **F.Mask, B.Mask** → Gerber.
- **F.SilkS, B.SilkS** → Gerber.
- **Edge.Cuts** → Gerber.
- **Drill** : onglet *Drill Files* → *.drl (Excellon), format 2:4.
- Empiler le tout dans un ZIP → upload sur JLCPCB.
  - Nombre de couches : 2, épaisseur 1,6 mm, finish HASL, cuivre 1 oz.
  - Certains composants (USB-C, ESP32-WROOM, TP4056, ME6211) peuvent être
    absents du catalogue JLCPCB → les souder soi-même ou passer en *Assembled by
    JLCPCB* uniquement les composants basiques.

## Structure

- `kicad\smart-gloves.kicad_pro` — projet KiCad.
- `kicad\smart-gloves.kicad_sch` — schéma généré (symboles + labels).
- `kicad\smart-gloves.kicad_pcb` — PCB généré (empreintes + zones + nets).
- `kicad\fp\` — empreintes officielles utilisées par le script.
- `kicad\tools\generate_kicad.py` — générateur.
- `wokwi\sketch.ino` — firmware ESP32 (non lié au PCB).

## Notes

- KiCad 8 et 9 n'étant pas installés sur la machine de génération, la validation
  est faite par analyse s-expression (parenthèses équilibrées + re-parse complet).
  À la première ouverture, KiCad peut signaler/recorriger des détails mineurs —
  normalement aucun changement nécessaire.