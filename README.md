# Theta Community Hub

Official community registry for [ThetaIDE](https://github.com/CameronEgb/Theta-IDE) plugins, reinforcement learning algorithms, symbolic models, and benchmark environments.

---

## 🌟 How It Works

1. **Decentralized & Free ($0.00)**: Package archives are hosted directly on the author's own GitHub Releases.
2. **Automated CI Validation**: Pull requests are automatically verified by GitHub Actions against schema requirements, integrity hashes and Theta's installer checks, then reviewed by a maintainer.
3. **Instant Global Distribution**: Manifests compile into a lightweight `index.json` published via GitHub Pages.

---

## 📦 Component Categories

| Category | Description |
|---|---|
| `plugin` | UI extensions, activity bar panels, telemetry tools |
| `method` | RL algorithms (PPO, CQL, SAC, hybrid agents) |
| `model` | Neural architectures and NeSy symbolic reasoners |
| `env` | Simulation wrappers and benchmark environments |
| `datamodule`, `evaluator`, `plotter` | Data loading, evaluation and figures |
| `experiment` | Pre-bundled benchmark configs and hyperparameter sweeps |
| `suite`, `package` | Dependency bundles and general packages |
| `tuner`, `scheduler` | Hyperparameter tuning and remote-site scheduling components |

ThetaIDE installs every package under `src/plugins/{components,app}/installed/<id>/`. A package's
config profiles stay inside it; users override them with files under `src/usr/config`.

Every listing uses the native package format: `storage_version: 3`, `api_version: 1`, explicit
`capabilities`, a `payload` of implementations, resources and configs, and config destinations
written as selectors relative to the config root (`model/my_model.yaml`). The registry entry
repeats these fields from the archive's `.theta_component.json`.

---

## 🚀 How to Submit a Component to the Hub

### Step 1: Package Your Release
1. Build the archive with ThetaIDE: `theta component export <your-package-folder>`.
2. Run the installer's checks on it, from a ThetaIDE checkout:
   `python -m src.app.components check your-package.zip`. It reports manifest and payload problems,
   imports from outside the SDK (`src.app.api`), and imports the package does not declare.
3. In your GitHub repository, create a release tag (e.g. `v1.0.0`) and attach the archive as a
   Release Asset. Any https host works; the hash below pins the exact file clients install.
4. Compute the SHA-256 hash of your archive:
   ```bash
   # On macOS
   shasum -a 256 your-package.zip

   # On Linux
   sha256sum your-package.zip
   ```

### Step 2: Create Your Manifest
In this repository, add a new JSON file under `registry/<category>/<your-component-id>.json`.

**Example (`registry/plugins/my-awesome-tool.json`):**
```json
{
  "id": "my-awesome-tool",
  "name": "My Awesome Tool",
  "kind": "plugin",
  "version": "1.0.0",
  "description": "Interactive visualization and telemetry panel for ThetaIDE.",
  "author": {
    "name": "Your Name",
    "github": "your-username"
  },
  "repository": "https://github.com/your-username/my-awesome-tool",
  "license": "MIT",
  "tags": ["visualization", "telemetry"],
  "storage_version": 3,
  "api_version": 1,
  "capabilities": [{"id": "my-awesome-tool", "kind": "plugin", "entry_point": "__init__.py:MyAwesomeTool"}],
  "payload": {"implementations": ["__init__.py"], "resources": [], "configs": {}},
  "releases": {
    "1.0.0": {
      "tag": "v1.0.0",
      "url": "https://github.com/your-username/my-awesome-tool/releases/download/v1.0.0/package.zip",
      "sha256": "4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a"
    }
  }
}
```

### Step 3: Test Locally
```bash
# Validate your manifest and the archive it points to
python scripts/validate_manifest.py --check-archives registry/plugins/my-awesome-tool.json

# Run Theta's installer checks on that archive (needs pyyaml, packaging and jsonschema)
python scripts/check_packages.py --ide path/to/ThetaIDE registry/plugins/my-awesome-tool.json

# Test index compilation
python scripts/build_index.py
```

### Step 4: Open a Pull Request
Submit a PR to `main`. GitHub Actions validates the manifest, downloads the archive, verifies its hash
and runs Theta's installer checks on it. A package is ordinary Python that runs with its users'
permissions, so a maintainer also reads the code before merging; the checks cannot tell whether code
is benign. Once merged, the component is available to every ThetaIDE user in the Community Hub.

---

## Share a settings preset

A settings preset is a ThetaIDE setup as one TOML file: theme, typography, sidebar layout, the plugins
that are on, hotkeys, editor and panel preferences. Users apply one from **Settings → Workspaces** in
ThetaIDE, which shows what it changes first and can undo it. Presets are listed in their own feed,
`dist/presets.json`, apart from components and plugins.

1. In ThetaIDE choose **Settings → Workspaces → Export preset…**, or run
   `theta preset export my-setup.toml --name "My setup" --description "What it is for"`.
   Machine settings, such as the backend, the terminal's shell and startup command and remembered
   file paths, are never exported.
2. Check it: `theta preset check my-setup.toml`.
3. Add the file as `presets/<id>-<version>.toml` and a listing as `registry/presets/<id>.json`
   ([schema](schemas/preset-v1.json)). The listing's `name` must equal the file's `[preset] name`.
   ```json
   {
     "id": "quiet-dark",
     "name": "Quiet dark",
     "kind": "preset",
     "version": "1.0.0",
     "description": "Nord, editorial type and tmux-style hotkeys.",
     "author": {"name": "Your Name", "github": "your-username"},
     "releases": {
       "1.0.0": {
         "url": "https://raw.githubusercontent.com/ThetaIDE/ThetaHub/main/presets/quiet-dark-1.0.0.toml",
         "sha256": "<shasum -a 256 presets/quiet-dark-1.0.0.toml>"
       }
     }
   }
   ```
4. Run `python scripts/validate_manifest.py --check-archives registry/presets/<id>.json` and
   `python scripts/build_index.py`, then open a pull request. The checks verify the file's hash and run
   `theta preset check` on it. A new version is a new file and a new release entry; earlier files stay.

---

## 🛠️ Repository Scripts

- `python scripts/validate_manifest.py`: Checks all manifests for schema conformity, package format 3 and config selectors, and preset listings; `--check-archives` also verifies each current archive's or preset file's hash and embedded manifest or `[preset]` name.
- `python scripts/check_packages.py --ide THETA_IDE REGISTRY_JSON...`: Runs Theta's installer checks on each entry's current archive without installing it, and `theta preset check` on each preset's file. Pull requests run it on every entry they change.
- `python scripts/build_index.py`: Compiles manifests into `dist/index.json` and `dist/index.min.json`, and settings presets into `dist/presets.json`.
