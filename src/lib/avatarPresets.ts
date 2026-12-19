/**
 * avatarPresets.ts — registry preset avatar LineWeave.
 *
 * Setiap preset = pasangan plate idle + plate rambut. Plate adalah SAMPLER
 * tekstur untuk shader LineWeave (bukan gambar yang ditampilkan): extractLines
 * mengklasifikasi piksel plate (putih low-sat / violet / emas) menjadi garis
 * partikel. Mesin partikel, shader, dan PRNG tidak tersentuh antar preset.
 *
 * Preset "mira" = aset P13 asli (jangan diubah — jejak sidik runbook §7.3).
 * Preset "donghua" = saintess half-body hasil trace referensi (XDoG, tanpa
 * likeness karakter berhak cipta; aset 100% buatan generator, provenance:
 * referensi eksternal milik user, traced).
 */

export type AvatarPreset = {
  id: string
  idlePlate: string
  hairPlate: string | null // null = pakai plate idle sebagai sumber rambut juga
}

export const AVATAR_PRESETS: Record<string, AvatarPreset> = {
  mira: {
    id: 'mira',
    idlePlate: '/humanoid/mira-idle-v1.webp',
    hairPlate: '/humanoid/mira-hair-v1.webp',
  },
  donghua: {
    id: 'donghua',
    idlePlate: '/humanoid/donghua-idle-v1.webp',
    hairPlate: '/humanoid/donghua-hair-v1.webp',
  },
}

export const DEFAULT_PRESET = 'mira'

/** Baca ?avatar=<id> dari URL dengan fallback aman ke preset default. */
export function presetFromLocation(loc: Location = window.location): AvatarPreset {
  const id = new URLSearchParams(loc.search).get('avatar') ?? DEFAULT_PRESET
  return AVATAR_PRESETS[id] ?? AVATAR_PRESETS[DEFAULT_PRESET]
}
