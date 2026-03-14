#!/bin/bash

# === CONFIGURATION ===
SERVER_IP="${1:?Usage: sudo ./grabber.sh <IP_SERVEUR>}"

# === HARDWARE INFO ===

HOSTNAME=$(hostname)
CPU=$(lscpu -eMODELNAME 2>/dev/null | tail -n1 | xargs || lscpu | grep "Model name" | cut -d: -f2 | xargs)
CPU_ID=$(sudo dmidecode -t processor 2>/dev/null | grep ID | head -n1 | cut -d: -f2 | sed 's/^ *//' || cat /etc/machine-id)
CPU_CORES_NUMBER=$(nproc)
CPU_THREADS_NUMBER=$(nproc)
CPU_FREQUENCY_MIN=$(lscpu | grep -i "min" | grep -i "MHz" | cut -d: -f2 | xargs || echo "N/A")
CPU_FREQUENCY_CUR=$(sudo dmidecode 2>/dev/null | grep "Current Speed" | head -n1 | cut -d: -f2 | xargs || echo "N/A")
CPU_FREQUENCY_MAX=$(sudo dmidecode 2>/dev/null | grep "Max Speed" | head -n1 | cut -d: -f2 | xargs || lscpu | grep "CPU max MHz" | cut -d: -f2 | xargs)
GPU_MODEL=$(lspci 2>/dev/null | grep -i vga | cut -d: -f3 | xargs || echo "N/A")
MB_SERIAL=$(sudo dmidecode 2>/dev/null | grep -A 4 "Base Board" | tail -n1 | cut -d: -f2 | sed 's/\ //' || echo "N/A")
CHASSIS_SERIAL=$(sudo dmidecode 2>/dev/null | grep -A 5 "Chassis" | grep "Serial Number" | cut -d: -f2 | sed 's/\ //' || echo "N/A")
RAM_SIZE=$(free -h | awk '/Mem:/ {print $2}')
RAM_GEN=$(sudo dmidecode -t memory 2>/dev/null | grep "Type:" | grep -v Unknown | tail -n1 | cut -d: -f2 | sed 's/\ //' || echo "DDR4")
RAM_NUMBER=$(sudo dmidecode --type memory 2>/dev/null | grep 'Size:' | grep -v "No Module" | wc -l || echo "1")
RAM_SLOTS_NUMBER=$(sudo dmidecode --type memory 2>/dev/null | grep "Number Of Devices" | cut -d: -f2 | xargs || echo "2")
MAC_ADRESS=$(ip link show | grep "link/ether" | head -n1 | awk '{print $2}')

# === NETWORK INFO ===

IPV4=$(ip route get 1.1.1.1 2>/dev/null | awk '/src/ {print $7}' || echo "N/A")
ROUTING=$(ip route show default 2>/dev/null | head -n 1 || echo "N/A")

# === SOFTWARE INFO ===

OS=$(lsb_release -ds 2>/dev/null || grep PRETTY_NAME /etc/os-release | cut -d'"' -f2)
ARCH=$(uname -m)
KERNEL=$(uname -r)

# === PARTITIONS INFO ===

get_partitions_json() {
    partitions=$(lsblk -J -o NAME,FSTYPE,SIZE,MOUNTPOINT | jq -c '.blockdevices[] | select(.type == "part" or (.children != null)) | .children[]? // . | select(.name | startswith("loop") | not) | select(.name | startswith("ram") | not)')

    if [ -z "$partitions" ]; then
        echo "[]"
        return
    fi

    echo "$partitions" | jq -s '
        map({
            nom: .name,
            fstype: (.fstype // "N/A"),
            total_size: .size,
            used_space: "N/A",
            mountpoint: (.mountpoint // "N/A")
        })
    '
}

PARTITIONS_JSON=$(get_partitions_json)

# === CONSTRUCTION JSON ===

json_data=$(jq -n \
    --arg host "$HOSTNAME" \
    --arg mb_serial "$MB_SERIAL" \
    --arg chassis_serial "$CHASSIS_SERIAL" \
    --arg cpu "$CPU" \
    --arg cpu_id "$CPU_ID" \
    --arg cpu_cores_number "$CPU_CORES_NUMBER" \
    --arg cpu_threads_number "$CPU_THREADS_NUMBER" \
    --arg cpu_frequency_min "$CPU_FREQUENCY_MIN" \
    --arg cpu_frequency_cur "$CPU_FREQUENCY_CUR" \
    --arg cpu_frequency_max "$CPU_FREQUENCY_MAX" \
    --arg gpu_model "$GPU_MODEL" \
    --arg ram_slots_number "$RAM_SLOTS_NUMBER" \
    --arg ram_number "$RAM_NUMBER" \
    --arg ram_size "$RAM_SIZE" \
    --arg ram_gen "$RAM_GEN" \
    --arg mac_adress "$MAC_ADRESS" \
    --arg ipv4 "$IPV4" \
    --arg routing "$ROUTING" \
    --arg os "$OS" \
    --arg arch "$ARCH" \
    --arg desktop "${XDG_CURRENT_DESKTOP:-N/A}" \
    --arg wm "${XDG_SESSION_TYPE:-N/A}" \
    --arg kernel "$KERNEL" \
    --argjson partitions "$PARTITIONS_JSON" \
    '{
        HARDWARE: {
            hostname: $host,
            mb_serial: $mb_serial,
            chassis_serial: $chassis_serial,
            cpu: $cpu,
            cpu_id: $cpu_id,
            cpu_cores_number: $cpu_cores_number,
            cpu_threads_number: $cpu_threads_number,
            cpu_frequency_min: $cpu_frequency_min,
            cpu_frequency_cur: $cpu_frequency_cur,
            cpu_frequency_max: $cpu_frequency_max,
            gpu_model: $gpu_model,
            ram_slots_number: $ram_slots_number,
            ram_number: $ram_number,
            ram_size: $ram_size,
            ram_gen: $ram_gen,
            mac_adress: $mac_adress,
            ipv4: $ipv4,
            routing: $routing,
            partitions: $partitions
        },
        SOFTWARE: {
            os: $os,
            arch: $arch,
            desktop: $desktop,
            wm: $wm,
            kernel: $kernel
        }
    }')

# === ENVOI AU SERVEUR ===

echo "Envoi des données vers http://$SERVER_IP:8000/endpoint"

curl -X POST "http://$SERVER_IP:8000/endpoint" \
    -H "Content-Type: application/json" \
    -d "$json_data" || echo "Erreur : serveur API non disponible"
