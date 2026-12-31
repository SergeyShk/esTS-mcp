FROM python:3.13-slim AS build

RUN pip install --no-cache-dir uv==0.13.12

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    ESTS_DATA_DIR=/opt/ests-mcp/data

WORKDIR /app
COPY pyproject.toml uv.lock README.md README.es.md LICENSE.txt ./
COPY ests_mcp ./ests_mcp
RUN uv sync --locked --no-default-groups --no-editable \
    && /app/.venv/bin/ests-mcp download \
    && rm -f "$ESTS_DATA_DIR"/dicts/*.tar.xz

# Only the environment and the dictionary get into the image: uv, the sources and the archives stay in the build stage
FROM python:3.13-slim

COPY --from=build /app/.venv /app/.venv
COPY --from=build /opt/ests-mcp/data /opt/ests-mcp/data

# The licenses of the server, the frequency dictionary, the dictionary of esMorph and the model of esSyntax
LABEL io.modelcontextprotocol.server.name="io.github.SergeyShk/ests-mcp" \
      org.opencontainers.image.source="https://github.com/SergeyShk/esTS-mcp" \
      org.opencontainers.image.description="MCP server for esTS: statistics of Spanish texts as tools for LLM agents" \
      org.opencontainers.image.licenses="MIT AND CC-BY-3.0 AND CC-BY-SA-4.0"

# On 0.0.0.0 fastmcp checks Host only when a list is set: an empty one leaves the local addresses
ENV PATH="/app/.venv/bin:$PATH" \
    ESTS_DATA_DIR=/opt/ests-mcp/data \
    FASTMCP_HTTP_ALLOWED_HOSTS=[] \
    MPLCONFIGDIR=/tmp/matplotlib
USER nobody
EXPOSE 8000
CMD ["ests-mcp", "--transport", "http", "--host", "0.0.0.0", "--port", "8000"]
