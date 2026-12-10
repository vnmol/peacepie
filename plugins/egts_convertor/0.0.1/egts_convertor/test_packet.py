
import logging
import traceback

from egts_convertor.packet import Packet


logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


class DummyParent:
    """Имитация родительского объекта Packet."""

    current_address = 0


def main():

    payload = (
        "01 00 02 0B 00 26 00 00 00 01 C7 22 00 00 00 94 1D 46 DD 1F 02 02 10 18 00 53 62 DB 1F A0 DA 46 07 AE 03 3B 02 41 00 00 00 00 00 00 00 00 05 00 00 A3 CF"
    )

    data = bytearray.fromhex(payload)

    print("=" * 60)
    print("EGTS PACKET DECODER")
    print("=" * 60)

    print(f"Размер данных: {len(data)} байт")
    print(f"Payload: {payload}")

    parent = DummyParent()
    packet = Packet(parent)

    pos = 0

    try:
        print("\nНачало декодирования...\n")

        pos = packet.decode_with_print(data, pos)

        print("\n" + "=" * 60)
        print("РЕЗУЛЬТАТ")
        print("=" * 60)

        print(f"Позиция: {pos}")
        print(f"Состояние: {packet.state}")
        print(f"Готов: {packet.is_ready()}")
        print(f"Количество записей: {len(packet.records)}")

        print("\nПакет:")
        print(packet)

        if pos < len(data):
            print("\nОстаток данных:")
            print(data[pos:].hex(" ").upper())

    except Exception as error:
        print("\nОШИБКА:")
        print(repr(error))
        traceback.print_exc()


if __name__ == "__main__":
    main()
