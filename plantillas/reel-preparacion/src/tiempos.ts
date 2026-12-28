// Todo en cuadros, a 30 por segundo.
export type Clip = [nombre: string, dura: number, y: number]; // y: qué altura de la toma se ve en el marco (0 a 100)
export const CRUCE = 10, PASE = 9;
export const PLACA_INI = 138;
export const PREP: Clip[][] = [
  [['p01_tomate', 51, 30], ['p02_tomate_cortado', 51, 45], ['p03_zanahoria', 54, 50]],
  [['p04_pollo_desmenuzado', 54, 42], ['p05_palta_abrir', 54, 35], ['p06_palta_cubos', 54, 45], ['p07_palta_con_pollo', 57, 38]],
  [['p08_pollo_barbacoa', 57, 70], ['p09_panceta_feteada', 51, 30], ['p10_panceta_picada', 51, 60], ['p11_panceta_dorada', 54, 70]]];
export const GIRA = 50, ABRE = 91, REMOLINO = ABRE;
export const ARMADO: Clip[] = [
  ['a01_base', 30, 50], ['a02_ar_jamon', 54, 45], ['a03_ar_zanahoria', 57, 45], ['a04_ar_tomate', 45, 45], ['a05_ar_lechuga', 42, 45],
  ['a06_ve_relleno', 66, 50], ['a07_ve_palta', 66, 45], ['a08_us_cheddar', 48, 45], ['a09_us_panceta', 48, 45], ['a10_us_pollo', 51, 45],
  ['a11_deco_alisar', 36, 45], ['a12_deco_panceta', 39, 45], ['a13_deco_palta', 60, 45]];
export const FOTO = 102, PLACA5 = 63, VACIA = 90, CIERRE = 172, FUNDE = 10;
// Mordidas del logo, desde el inicio de la placa final: el pancito se detiene en el cuadro 67.
export const MORDIDAS = [76, 88, 100], MORDIDAS_INI = [74, 84, 94];
export const duraGrupo = PREP.map((g) => g.reduce((s, c) => s + c[1] - CRUCE, CRUCE));
export const iPrep = duraGrupo.map((_, i) => PLACA_INI - PASE + duraGrupo.slice(0, i).reduce((s, d) => s + d - PASE, 0));
export const iRem = iPrep[2] + duraGrupo[2];
export const iArm = iRem + ABRE;
const suma = (n: number) => ARMADO.slice(0, n).reduce((s, c) => s + c[1], 0);
export const PARTES = [1, 5, 7, 10, 13].map(suma); // Argentina, Venezuela, Estados Unidos, decoración, fin (desde iArm)
export const iFoto = iArm + PARTES[4] - FUNDE, iPlaca5 = iFoto + FOTO, iVacia = iPlaca5 + PLACA5, iCierre = iVacia + VACIA - FUNDE;
export const TOTAL = iCierre + CIERRE;
