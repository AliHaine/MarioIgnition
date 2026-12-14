"""Windows : A/D et Espace -> MQTT. Ctrl+C pour quitter."""

import ctypes
import time

import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883
TOPIC = "mario/input/direction"
JUMP_TOPIC = "mario/input/jump"
TOPICS = (
    TOPIC,
    JUMP_TOPIC,
    "mario/input/direction_y",
    "mario/input/run",
    "mario/input/spin_jump"
)

get_key = ctypes.windll.user32.GetAsyncKeyState
get_key.argtypes = [ctypes.c_int]
get_key.restype = ctypes.c_short


def down(key):
    return bool(get_key(key) & 0x8000)


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="mario-keyboard")
    client.connect_timeout = 2
    client.will_set(TOPIC, "0", qos=1)
    previous = None
    try:
        print("Connexion MQTT...", flush=True)
        client.connect(BROKER, PORT, keepalive=5)
        deadline = time.monotonic() + 3
        print("A = gauche | D = droite | Espace = saut | Ctrl+C = quitter", flush=True)
        while True:
            if down(0x11) and down(0x43):  # Ctrl + C, meme hors du terminal.
                break
            if client.loop(timeout=0.01) != mqtt.MQTT_ERR_SUCCESS:
                raise ConnectionError("Connexion MQTT interrompue")
            if not client.is_connected():
                if time.monotonic() >= deadline:
                    raise ConnectionError("Le broker ne repond pas")
                continue
            state = (
                int(down(0x44)) - int(down(0x41)),  # D / A
                int(down(0x20)),                    # Espace
                int(down(0x53)) - int(down(0x57)),  # S / W
                int(down(0x10)),                    # Maj
                int(down(0x45))                     # E
            )

            for index, topic in enumerate(TOPICS):
                if previous is None or state[index] != previous[index]:
                    client.publish(topic, str(state[index]), qos=1)
            previous = state
    except KeyboardInterrupt:
        pass
    except OSError as error:
        print("MQTT : %s" % error, flush=True)
    finally:
        try:
            if client.is_connected():
                pending = [
                    client.publish(topic, "0", qos=1)
                    for topic in TOPICS
                ]
                deadline = time.monotonic() + 0.5
                while time.monotonic() < deadline and not all(p.is_published() for p in pending):
                    if client.loop(timeout=0.01) != mqtt.MQTT_ERR_SUCCESS:
                        break
        except (OSError, RuntimeError, KeyboardInterrupt):
            pass
        finally:
            client.disconnect()
        print("Arrete.", flush=True)


if __name__ == "__main__":
    main()
