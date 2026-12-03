// Status vocabulary and sensor thresholds (docs/ui-polish/design-system.md, CONTRACT 3.1).
// Status is always symbol + word + colour.
export const STATUS = {
  ok: { symbol: '●', word: 'OK', tone: 'ok' },
  warning: { symbol: '▲', word: 'Attention', tone: 'warn' },
  danger: { symbol: '▲', word: 'Danger', tone: 'danger' },
  fatigue: { symbol: '▲', word: 'Fatigue', tone: 'warn' },
  inconnu: { symbol: '○', word: 'Inconnu', tone: 'muted' },
  info: { symbol: '●', word: 'Info', tone: 'muted' },
}

export function statusOf(key) {
  return STATUS[key] || STATUS.inconnu
}

// dir 'up': higher is worse (▲). dir 'down': lower is worse (▼).
export const SENSORS = {
  temperature: { min: 0, max: 60, warn: 45, danger: 50, dir: 'up' },
  humidite: { min: 0, max: 100 },
  vent: { min: 0, max: 100, warn: 50, danger: 70, dir: 'up' },
  frequence_cardiaque: { min: 40, max: 200, warn: 130, danger: 150, dir: 'up' },
  hydratation: { min: 0, max: 100, warn: 50, danger: 35, dir: 'down' },
  batterie_robot: { min: 0, max: 100, warn: 30, danger: 15, dir: 'down' },
}

export const SENSOR_ORDER = ['temperature', 'hydratation', 'frequence_cardiaque', 'vent', 'humidite', 'batterie_robot']
