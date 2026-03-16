{
  description = "Exxora - AI Performance Marketing Platform";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };

        python = pkgs.python312;

        # Project-scoped cache/env directory (outside project tree)
        envDir = "$HOME/.cache/exxora";

        # System libraries needed by Python packages (crawl4ai, grpc, etc.)
        pythonBuildInputs = with pkgs; [
          openssl
          zlib
          libffi
          gcc
          gnumake
          cmake
          stdenv.cc.cc.lib
        ];

        libPath = pkgs.lib.makeLibraryPath pythonBuildInputs;
      in
      {
        devShells = {
          default = pkgs.mkShell {
            name = "exxora";

            buildInputs = with pkgs; [
              # Python 3.12
              python
              python.pkgs.pip
              python.pkgs.virtualenv

              # uv — fast Python package manager
              uv

              # Node.js 22 LTS for frontend
              nodejs_22

              # Google Cloud SDK (project-scoped auth)
              google-cloud-sdk

              # Build toolchain for native Python extensions
              gcc
              gnumake
              cmake
              pkg-config

              # System libraries for Python packages
              openssl
              zlib
              libffi

              # Playwright system dependencies (for crawl4ai)
              playwright-driver.browsers

              # Docker (compose is included)
              docker-compose

              # Infrastructure as Code
              opentofu

              # General dev tools
              curl
              jq
              git
            ];

            shellHook = ''
              # ── Environment root (outside project tree) ─────────────
              EXXORA_ENV="${envDir}"
              mkdir -p "$EXXORA_ENV"

              # ── Native library paths ────────────────────────────────
              export LD_LIBRARY_PATH="${libPath}:$LD_LIBRARY_PATH"
              export C_INCLUDE_PATH="${pkgs.openssl.dev}/include:$C_INCLUDE_PATH"
              export LIBRARY_PATH="${libPath}:$LIBRARY_PATH"

              # ── uv config (cache outside project) ──────────────────
              export UV_CACHE_DIR="$EXXORA_ENV/uv-cache"
              mkdir -p "$UV_CACHE_DIR"

              # ── Python virtualenv via uv ───────────────────────────
              export VIRTUAL_ENV="$EXXORA_ENV/venv"
              if [ ! -d "$VIRTUAL_ENV" ]; then
                echo "Creating virtualenv at $VIRTUAL_ENV ..."
                uv venv "$VIRTUAL_ENV" --python "$(command -v python)"
              fi
              source "$VIRTUAL_ENV/bin/activate"

              # Auto-install/sync deps when requirements.txt changes
              _marker="$VIRTUAL_ENV/.deps-installed"
              _req="$PWD/backend/requirements.txt"

              if [ ! -f "$_marker" ] || [ "$_req" -nt "$_marker" ]; then
                echo "Syncing backend dependencies via uv ..."
                uv pip install -r "$_req"
                touch "$_marker"
                echo "Dependencies installed."
              fi

              # ── Playwright / crawl4ai ──────────────────────────────
              # crawl4ai uses patchright (undetected Playwright fork),
              # which needs browsers installed via `playwright install chromium`.
              # We store them in the project cache dir to keep them writable.
              export PLAYWRIGHT_BROWSERS_PATH="$EXXORA_ENV/playwright"
              if [ ! -d "$PLAYWRIGHT_BROWSERS_PATH" ]; then
                echo "Installing Playwright browsers for crawl4ai ..."
                mkdir -p "$PLAYWRIGHT_BROWSERS_PATH"
                playwright install chromium
              fi

              # ── Google Cloud (project-scoped) ──────────────────────
              export CLOUDSDK_CONFIG="$PWD/.gcloud"
              mkdir -p "$CLOUDSDK_CONFIG"
              export GOOGLE_APPLICATION_CREDENTIALS="$CLOUDSDK_CONFIG/application_default_credentials.json"
              export GOOGLE_CLOUD_PROJECT="exxora"
              export GOOGLE_CLOUD_LOCATION="us-central1"
              export GOOGLE_GENAI_USE_VERTEXAI="true"

              # ── Node modules (frontend) ────────────────────────────
              if [ -f "$PWD/frontend/package.json" ] && [ ! -d "$PWD/frontend/node_modules" ]; then
                echo "Installing frontend dependencies ..."
                (cd "$PWD/frontend" && npm install)
              fi

              # ── Git config (project-scoped) ────────────────────────
              git config --local user.name "Abhishek Sharma"
              git config --local user.email "abhi.asno1@gmail.com"

              # ── Info ───────────────────────────────────────────────
              echo ""
              echo "Exxora dev environment ready!"
              echo "   Env:     $EXXORA_ENV"
              echo "   Python:  $(python --version)"
              echo "   Node:    $(node --version)"
              echo "   GCloud:  $CLOUDSDK_CONFIG"
              echo ""
            '';
          };
        };
      }
    );
}
