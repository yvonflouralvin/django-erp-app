def normalize_host(host: str) -> str:
    """
    isp.saas.cd:8000 -> ISP_SAAS_CD
    """
    host = host.split(":")[0]
    return host.replace(".", "_").upper()