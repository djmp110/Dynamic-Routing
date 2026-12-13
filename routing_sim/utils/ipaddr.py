def mask_to_len(mask: str) -> int:
    try:
        return sum(bin(int(x)).count("1") for x in mask.split("."))
    except Exception:
        return 0


def ip_in_subnet(ip: str, network: str, mask: str) -> bool:
    try:
        i = list(map(int, ip.split(".")))
        n = list(map(int, network.split(".")))
        m = list(map(int, mask.split(".")))
        return all((a & b) == (c & b) for a, b, c in zip(i, m, n))
    except Exception:
        return False


def compute_network(ip: str, mask: str) -> str:
    try:
        i = list(map(int, ip.split(".")))
        m = list(map(int, mask.split(".")))
        return ".".join(str(a & b) for a, b in zip(i, m))
    except Exception:
        return ""