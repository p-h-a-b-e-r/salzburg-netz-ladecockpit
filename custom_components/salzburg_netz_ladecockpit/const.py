"""Constants for Salzburg Netz Lade-Cockpit."""

DOMAIN = "salzburg_netz_ladecockpit"

CONF_GRID_POWER_ENTITY = "grid_power_entity"
CONF_GRID_ENERGY_ENTITY = "grid_energy_entity"
CONF_WALLBOX_POWER_ENTITY = "wallbox_power_entity"
CONF_CAR_BRAND = "car_brand"
CONF_PHASES = "phases"
CONF_PEAK_LIMIT_KW = "peak_limit_kw"
CONF_BUFFER_KW = "buffer_kw"
CONF_CONTROL_MODE = "control_mode"
CONF_EVCC_MQTT_TOPIC = "evcc_mqtt_topic"

DEFAULT_PEAK_LIMIT_KW = 4.6
DEFAULT_BUFFER_KW = 0.2
DEFAULT_PHASES = 3
DEFAULT_EVCC_TOPIC = "evcc/loadpoints/1"

# Salzburg Netz SNE-T-V 2027 (Entwurf, Netzebene 7, netto)
LP_RATE_LE_10KW_NET = 2.10
LP_RATE_GT_10KW_NET = 3.15
VAT_FACTOR = 1.20

# Fahrzeug-Profile: (Anzeigename, Mindeststrom in A)
CAR_BRANDS = {
    "vw_meb": ("VW ID-Serie / Skoda / Cupra (MEB)", 6),
    "tesla": ("Tesla (Model 3 / Y / S / X)", 6),
    "hyundai_kia": ("Hyundai / Kia (E-GMP)", 6),
    "bmw_mercedes": ("BMW / Mercedes-Benz", 6),
    "renault_zoe": ("Renault Zoe / Smart (min. 8 A)", 8),
    "generic": ("Sonstiges E-Auto (Standard 6 A)", 6),
}

CONTROL_MODES = {
    "monitor_only": "Nur Überwachung & Empfehlung (keine aktive Steuerung)",
    "evcc_mqtt": "evcc über MQTT (maxCurrent / mode automatisch setzen)",
}
