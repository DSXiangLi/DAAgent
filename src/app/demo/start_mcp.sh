export HTTPX_READ_TIMEOUT=3600  # 1小时
export HTTPX_CONNECT_TIMEOUT=30
export HTTPX_POOL_TIMEOUT=30

python -m src.mcp_servers.e2b_high_level.server