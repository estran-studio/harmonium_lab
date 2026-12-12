VENV := .venv
PYTHON := $(VENV)/bin/python3
PIP := $(VENV)/bin/pip
LAB := $(VENV)/bin/harmonium-lab
REFS_DIR := references
GENERATED_DIR := ../harmonium/harmonium_core/target/generated_music
REPORTS_DIR := target/quality_reports
TRAD_DIR := corpus/trad

.PHONY: setup corpus profiles trad-corpus trad-render trad-profiles trad-ornaments check-cells profile-draft test lab-export suite gate clean help trad-sf2 feet-preview fiddle-samples fiddle-sf2 fiddle-compare engine-tunes engine-reels
.PHONY: style-distance seed-variety p2-extract p2-enrich styles-distance
.PHONY: backing-fetch backing-measures backing-values backing-validate judge judge-run judge-report style-check

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# ════════════════════════════════════════════════════════════════════
# SETUP
# ════════════════════════════════════════════════════════════════════

setup: $(VENV)/bin/activate ## Create venv and install harmonium_lab
$(VENV)/bin/activate:
	python3 -m venv $(VENV)
	$(PIP) install -e ".[dev]"

# ════════════════════════════════════════════════════════════════════
# REFERENCE CORPUS
# ════════════════════════════════════════════════════════════════════

corpus: ## Download reference MIDI corpus (28 files, 5 categories)
	bash scripts/download_corpus.sh

profiles: setup ## Build reference profiles from corpus MIDI files
	@for cat in ambient jazz-calm jazz-upbeat training-backing classical-simple; do \
		echo "Building profile: $$cat..."; \
		$(LAB) profile \
			--input "$(REFS_DIR)/$$cat" \
			--category "$$cat" \
			--output "$(REFS_DIR)/$$cat/profile.json"; \
	done
	@echo "All profiles built."

CORPUS_ROOT ?= corpus
trad-ornaments: setup ## Mesurer les ornements écrits ABC par tradition, position et source (DS-T10)
	$(LAB) trad-ornaments --corpus-root $(CORPUS_ROOT)

trad-profiles: setup ## Build trad type profiles from corpus/* (DS-T3/D5/DS-T6)
	@if [ -d corpus/trad/tunes ]; then \
		for type in reel jig waltz march quadrille cotillon; do \
			if [ -d "corpus/trad/tunes/$$type" ]; then \
				echo "Building trad profile (quebecois): $$type..."; \
				$(LAB) trad-profile \
					--type "$$type" \
					--corpus "corpus/trad" \
					--output "$(REFS_DIR)/trad-$$type/profile.json"; \
			fi; \
		done; \
	fi
	@if [ -d corpus/acadienne/tunes ]; then \
		for type in reel jig hornpipe march waltz; do \
			if [ -d "corpus/acadienne/tunes/$$type" ]; then \
				count=$$(ls corpus/acadienne/tunes/$$type/*.abc 2>/dev/null | wc -l | tr -d ' '); \
				if [ "$$count" -ge 15 ]; then \
					echo "Building trad profile (acadienne): $$type ($$count tunes)..."; \
					$(LAB) trad-profile \
						--type "$$type" \
						--corpus "corpus/acadienne" \
						--output "$(REFS_DIR)/trad-acadienne-$$type/profile.json"; \
				fi; \
			fi; \
		done; \
	fi
	@if [ -d corpus/britannique_coloniale/tunes ]; then \
		for type in reel jig hornpipe march waltz; do \
			if [ -d "corpus/britannique_coloniale/tunes/$$type" ]; then \
				count=$$(ls corpus/britannique_coloniale/tunes/$$type/*.abc 2>/dev/null | wc -l | tr -d ' '); \
				if [ "$$count" -ge 15 ]; then \
					echo "Building trad profile (britannique_coloniale): $$type ($$count tunes)..."; \
					$(LAB) trad-profile \
						--type "$$type" \
						--corpus "corpus/britannique_coloniale" \
						--output "$(REFS_DIR)/trad-britannique_coloniale-$$type/profile.json"; \
				fi; \
			fi; \
		done; \
	fi
	@echo "All trad profiles built."

check-cells: ## Validate a mined CellBank TOML with the engine parser (FILE=path, default target/mined/reel_cells.toml)
	cargo run -q -p harmonium-cli --release --manifest-path $(ENGINE_DIR)/Cargo.toml -- \
		--check-cells $(abspath $(if $(FILE),$(FILE),target/mined/reel_cells.toml))

profile-draft: setup ## Build a preliminary trad style profile (TYPE=..., CORPUS=..., METER=..., EIGHTHS=...)
	@test -n "$(TYPE)" || (echo "Usage: make profile-draft TYPE=jig|waltz|march [CORPUS=dir] [METER=4/4] [EIGHTHS=8]"; exit 2)
	$(LAB) profile-draft --type "$(TYPE)" --corpus "$(if $(CORPUS),$(CORPUS),$(TRAD_DIR))" $(if $(METER),--meter "$(METER)",) $(if $(EIGHTHS),--eighths-per-bar $(EIGHTHS),)

# ════════════════════════════════════════════════════════════════════
# TRAD CORPUS (specs/001-trad-dataset)
# ════════════════════════════════════════════════════════════════════

TRADITION ?= all
trad-corpus: setup ## Download + normalise trad corpus (TRADITION=all|quebecoise|acadienne|britannique_coloniale)
	$(LAB) trad-corpus --tradition $(TRADITION)

trad-render: setup ## Render des airs réels à armes égales → target/trad_render/ (seed fixe; NO_FEET=1 pour omettre les pieds)
	$(LAB) trad-render --type reel --limit 20 $(if $(SOUNDFONT),--soundfont $(SOUNDFONT),) $(if $(NO_FEET),--no-feet,)
	$(LAB) trad-render --type jig --limit 20 $(if $(SOUNDFONT),--soundfont $(SOUNDFONT),) $(if $(NO_FEET),--no-feet,)
	$(LAB) trad-render --type waltz --limit 20 $(if $(SOUNDFONT),--soundfont $(SOUNDFONT),) $(if $(NO_FEET),--no-feet,)

fiddle-samples: setup ## Télécharge les SF2 autorisées du manifeste SK3 (cache privé)
	$(PYTHON) -m harmonium_lab.trad.fiddle_samples $(if $(OFFLINE),--offline,)

fiddle-sf2: setup ## Construit les violons SK4 (VSCO CC0, FluidR3 MIT), cache privé
	$(PYTHON) -m harmonium_lab.trad.fiddle_sf2 $(if $(OFFLINE),--offline,)

fiddle-compare: setup ## Trois vrais reels × violons SK3/SK4 anonymes → target/fiddle_compare/
	$(PYTHON) -m harmonium_lab.trad.fiddle_compare $(if $(OFFLINE),--offline,)

# ── Pieds SK1 : SoundFont podorythmie + écoute de contrôle ──
# FEET_SF2 : sortie (défaut auto : ../harmonium/assets/ si le moteur est
# à côté, sinon target/). SOUNDFONT : GeneralUser pour feet-preview.
trad-sf2: setup ## Échantillons → prepared → ../harmonium/assets/harmonium_trad.sf2
	$(LAB) feet-fetch
	$(LAB) feet-prepare
	$(LAB) feet-sf2 $(if $(FEET_SF2),--output $(FEET_SF2),)

feet-preview: setup ## Pieds seuls (8 mes.) + reel complet avec nouveaux pieds
	$(LAB) feet-preview $(if $(SOUNDFONT),--soundfont $(SOUNDFONT),) $(if $(FEET_SF2),--feet-soundfont $(FEET_SF2),)

# Banques procédurales : le nom vient de BANK, jamais du code Python.
BANK_DIR ?= samples/$(BANK)
bank-sf2: setup ## Construit une banque : BANK=<nom> [BANK_SF2=sortie.sf2]
	@test -n "$(BANK)" || (echo "Usage: make bank-sf2 BANK=<nom> [BANK_SF2=sortie.sf2]"; exit 2)
	$(PYTHON) -m harmonium_lab.bank.prepare --root "$(BANK_DIR)"
	$(PYTHON) -m harmonium_lab.bank.build --root "$(BANK_DIR)" $(if $(BANK_SF2),--output "$(BANK_SF2)",)

bank-compare: setup ## Écoute/mesures : BANK_SF2=banque.sf2 COMPARE_ARGS='--midis ... --tracks ... [--sustain 81:32:6]'
	@test -n "$(BANK_SF2)" || (echo "BANK_SF2 requis"; exit 2)
	$(PYTHON) -m harmonium_lab.bank.compare --bank "$(BANK_SF2)" $(COMPARE_ARGS)

# ── Moteur : exports par style pour trad-compare / blindtest ──
# ENGINE_DIR vaut ../harmonium par défaut ; STYLE est l'id du profil moteur.
ENGINE_DIR ?= ../harmonium
ENGINE_TUNES_DIR := target/engine_tunes
N ?= 20
STYLE ?= reel_quebecois
ENGINE_BARS ?= 36
PERCUSSION ?= 1

engine-tunes: setup ## Exporte N airs moteur (STYLE=id, seeds 1..N) → target/engine_tunes/<id>/
	@test -f "$(ENGINE_DIR)/Cargo.toml" || (echo "Moteur introuvable: $(ENGINE_DIR)"; exit 2)
	@mkdir -p "$(ENGINE_TUNES_DIR)/$(STYLE)"
	@for s in $$(seq 1 $(N)); do \
		cargo run -q -p harmonium-cli --release --manifest-path $(ENGINE_DIR)/Cargo.toml -- \
			--soundfont $(ENGINE_DIR)/assets/GeneralUser-GS.sf2 --export --bars $(ENGINE_BARS) --profile $(ENGINE_DIR)/profiles/$(STYLE) --seed $$s --percussion $(PERCUSSION) \
			--record-wav $(ENGINE_TUNES_DIR)/$(STYLE)/$(STYLE)_seed$${s}.wav \
			--record-midi $(ENGINE_TUNES_DIR)/$(STYLE)/$(STYLE)_seed$${s}.mid \
			--record-truth $(ENGINE_TUNES_DIR)/$(STYLE)/$(STYLE)_seed$${s}.json \
			> "$(ENGINE_TUNES_DIR)/$(STYLE)/$(STYLE)_seed$${s}.log" 2>&1; \
		status=$$?; cat "$(ENGINE_TUNES_DIR)/$(STYLE)/$(STYLE)_seed$${s}.log"; \
		test $$status -eq 0 || exit $$status; \
	done
	@echo "Engine tunes in $(ENGINE_TUNES_DIR)/$(STYLE)/"

engine-reels: ## Compatibilité d'usage : exporte uniquement reel_quebecois
	$(MAKE) engine-tunes STYLE=reel_quebecois N=$(N) ENGINE_BARS=32

# ── Distance d'un profil à son corpus de référence (phase 014, M1) ──
# Rien de spécifique à un jeu : profil, références et pistes viennent des arguments.
#   make style-distance PROFILE=nt_desert REF=nt-desert TRACKS=02_flashyn,19_a_way \
#        STYLE_CORPUS=/chemin/corpus/nuclear_throne CONTEXT="type=zone" \
#        BANKS="nt_desert=$(ENGINE_DIR)/assets/nt_desert.sf2 generaluser=$(ENGINE_DIR)/assets/GeneralUser-GS.sf2"
# STYLE_CORPUS contient manifest.jsonl, les fichiers audio (champ `file`) et
# transcriptions/ (transcriptions et audio hors dépôt, principe VII).
# Sortie versionnée : references/$(REF)/distance-$(PROFILE).json ; rendus et cache hors dépôt.
DIST_SEEDS ?= 10
DIST_BARS ?= 48
BANKS ?= generaluser=$(ENGINE_DIR)/assets/GeneralUser-GS.sf2
STYLE_DIST_DIR := target/style_distance

style-distance: setup ## PROFILE=id|dossier REF=dossier TRACKS=id,id STYLE_CORPUS=dir [BANKS=label=sf2 ...] [CONTEXT=champ=val] [DIST_SEEDS=10] [DIST_BARS=48] [DIST_OUT=fichier.json]
	@test -n "$(PROFILE)" -a -n "$(REF)" -a -n "$(TRACKS)" -a -n "$(STYLE_CORPUS)" || \
		(echo "Usage: make style-distance PROFILE=<id> REF=<dossier references/> TRACKS=<id,id> STYLE_CORPUS=<dir> [BANKS=label=sf2 ...] [CONTEXT=champ=val]"; exit 2)
	@test -f "$(ENGINE_DIR)/Cargo.toml" || (echo "Moteur introuvable: $(ENGINE_DIR)"; exit 2)
	$(PYTHON) -m harmonium_lab.styledist --profile "$(PROFILE)" --tracks "$(TRACKS)" \
		--manifest "$(STYLE_CORPUS)/manifest.jsonl" --corpus-root "$(STYLE_CORPUS)" \
		$(if $(CONTEXT),--context $(CONTEXT),) \
		$(if $(wildcard $(STYLE_CORPUS)/transcriptions),--transcriptions "$(STYLE_CORPUS)/transcriptions",) \
		$(if $(wildcard $(REFS_DIR)/$(REF)/grids.json),--grids "$(REFS_DIR)/$(REF)/grids.json",) \
		$(if $(STEPS_PER_BAR),--steps-per-bar $(STEPS_PER_BAR),) \
		--engine-dir "$(ENGINE_DIR)" $(foreach b,$(BANKS),--bank "$(b)") \
		--seeds $(DIST_SEEDS) --bars $(DIST_BARS) --work-dir "$(STYLE_DIST_DIR)" \
		-o "$(if $(DIST_OUT),$(DIST_OUT),$(REFS_DIR)/$(REF)/distance-$(PROFILE).json)" --markdown

# ── Variété par graine et alternatives extraites P2 (phase 018) ──
# make seed-variety ENGINE_DIR=~/Project/bascanada/harmonium [LABEL=V1] [VARIETY_PROFILES="nt_desert isaac_cellar /tmp/…/isaac_basement_p2"]
#   Graines 1..VARIETY_SEEDS × VARIETY_BARS mesures ; JSON + tableau. ENGINE_BIN : binaire harmonium-cli déjà compilé.
# make p2-extract ENGINE_DIR=… CORPUS_ROOT=~/Project/bascanada/harmonium_lab/corpus [P2_PROFILES="isaac_cellar"]
#   Écrit references/<profil>/proposals/<profil>.toml (transcriptions hors dépôt, principe VII).
# make p2-enrich ENGINE_DIR=… PROFILE=isaac_cellar PROPOSAL=references/isaac-cellar/proposals/isaac_cellar.toml OUT=/tmp/…/isaac_cellar_p2
#   Copie temporaire du profil enrichie des propositions (poids rééquilibrés ; RAW_WEIGHTS=1 pour les effectifs bruts).
VARIETY_PROFILES ?= nt_desert isaac_basement isaac_cellar isaac_burning isaac_downpour
VARIETY_SEEDS ?= 16
VARIETY_BARS ?= 64
VARIETY_DIR ?= target/seed_variety

seed-variety: setup ## Variété par graine : [VARIETY_PROFILES="id|dossier ..."] [LABEL=V1] [VARIETY_SEEDS=16] [VARIETY_BARS=64] [ENGINE_BIN=harmonium-cli]
	$(LAB) seed-variety $(foreach p,$(VARIETY_PROFILES),--profile "$(p)") \
		--seeds $(VARIETY_SEEDS) --bars $(VARIETY_BARS) --engine-dir "$(ENGINE_DIR)" \
		$(if $(ENGINE_BIN),--engine-bin "$(ENGINE_BIN)",) $(if $(LABEL),--label "$(LABEL)",) \
		--work-dir "$(VARIETY_DIR)" -o "$(VARIETY_DIR)/seed-variety$(if $(LABEL),-$(LABEL),).json" --markdown

P2_PROFILES ?= isaac_basement isaac_cellar isaac_burning isaac_downpour nt_desert

p2-extract: setup ## Propositions P2 : CORPUS_ROOT=<dossier avec isaac/ et nuclear_throne/> [P2_PROFILES="id ..."]
	$(LAB) p2-extract $(foreach p,$(P2_PROFILES),--profile $(p)) --engine-dir "$(ENGINE_DIR)" \
		--corpus-root "$(CORPUS_ROOT)" --refs "$(STYLES_REFS)"

p2-enrich: setup ## Copie enrichie : PROFILE=id PROPOSAL=toml OUT=dossier [RAW_WEIGHTS=1]
	@test -n "$(PROFILE)" -a -n "$(PROPOSAL)" -a -n "$(OUT)" || (echo "Usage: make p2-enrich PROFILE=<id> PROPOSAL=<toml> OUT=<dossier>"; exit 2)
	$(LAB) p2-enrich --profile "$(PROFILE)" --proposal "$(PROPOSAL)" --out "$(OUT)" \
		--engine-dir "$(ENGINE_DIR)" $(if $(RAW_WEIGHTS),--raw-weights,)

# ── Accompagnement mesuré : profil `wjazzd_swing` (phase 018, E7) ──
# Sources en cache gitignoré (corpus/{wjazzd,gmd,jtd}/raw/), SHA256 vérifié avant toute lecture ;
# manifestes, VERSION et mesures agrégées (references/wjazzd-swing/) versionnés.
# make backing-fetch      télécharge et vérifie WJazzD (ODbL), GMD (CC BY 4.0), JTD (MIT)
# make backing-measures   manifestes + mesures de basse, de batterie et de timing
# make backing-values     percussion.toml et poids de basse du profil, depuis les mesures
#                         (OUT=<fichier> écrit le percussion.toml ; HEADER=<fichier> son en-tête)
# make backing-validate   basse générée par le moteur contre WJazzD : PROFILES="id=dossier ..." [BACKING_SEEDS=8] [BACKING_SEED_START=1]
#                         [BACKING_BARS=56] [BACKING_GROUPS="all blues"] [BACKING_OUT=references/wjazzd-swing/validation-bass.json]
BACKING_SEEDS ?= 8
BACKING_SEED_START ?= 1
BACKING_BARS ?= 56
BACKING_GROUPS ?= all
BACKING_OUT ?= references/wjazzd-swing/validation-bass.json

backing-fetch: setup ## Télécharge et vérifie les sources d'accompagnement (WJazzD, GMD, JTD)
	$(PYTHON) -m harmonium_lab.backing.wjazzd --fetch
	$(PYTHON) -m harmonium_lab.backing.drums --fetch
	$(PYTHON) -m harmonium_lab.backing.timing --fetch

backing-measures: setup ## Manifestes et mesures agrégées (basse, batterie, timing) dans references/wjazzd-swing/
	$(PYTHON) -m harmonium_lab.backing.wjazzd --manifest
	$(PYTHON) -m harmonium_lab.backing.bass_measures
	$(PYTHON) -m harmonium_lab.backing.drums --manifest --measures
	$(PYTHON) -m harmonium_lab.backing.timing --manifest --measures

backing-values: setup ## Poids de basse et percussion.toml du profil : [OUT=fichier] [HEADER=fichier]
	$(PYTHON) -m harmonium_lab.backing.engine_values --table \
		$(if $(OUT),--percussion "$(OUT)",) $(if $(HEADER),--header "$(HEADER)",)

backing-validate: setup ## Basse générée vs WJazzD : PROFILES="id=dossier ..." [ENGINE_BIN=harmonium-cli] [BACKING_SEEDS=8]
	@test -n "$(PROFILES)" || (echo 'Usage: make backing-validate PROFILES="wjazzd_swing=../harmonium/profiles/wjazzd_swing ..."'; exit 2)
	$(PYTHON) -m harmonium_lab.backing.validate --engine-dir "$(ENGINE_DIR)" \
		$(if $(ENGINE_BIN),--engine-bin "$(ENGINE_BIN)",) $(foreach p,$(PROFILES),--profile "$(p)") \
		--seeds $(BACKING_SEEDS) --seed-start $(BACKING_SEED_START) --bars $(BACKING_BARS) $(foreach g,$(BACKING_GROUPS),--group $(g)) \
		-o "$(BACKING_OUT)" --markdown

# ── Accompagnement mesuré : bibliothèque de styles (phase 019, L2) ──
# make backing-gmd        GMD complet (CC BY 4.0) : corpus/gmd/manifest.jsonl (1 150 fichiers) et references/gmd-*/
# make backing-wjazzd     WJazzD BALLAD / TWOBEAT / LATIN / FUNK : references/wjazzd-{ballad,twobeat,latin,funk}/
# make backing-jtd-tempo  JTD : swing et micro-timing par tempo : references/jtd-swing-tempo/
# make backing-l2         les trois, dans l'ordre (fetch puis mesures)
.PHONY: backing-gmd backing-wjazzd backing-jtd-tempo backing-l2

backing-gmd: setup ## GMD complet : manifeste (tous les fichiers) et references/gmd-*/ (batterie par style)
	$(PYTHON) -m harmonium_lab.backing.gmd_styles

backing-wjazzd: setup ## WJazzD BALLAD, TWOBEAT, LATIN, FUNK : mesures de basse dans references/wjazzd-<sous-ensemble>/
	$(PYTHON) -m harmonium_lab.backing.wjazzd --fetch
	$(PYTHON) -m harmonium_lab.backing.wjazzd_subsets

backing-jtd-tempo: setup ## JTD : swing et micro-timing par classe de tempo, courbe pour A6 (references/jtd-swing-tempo/)
	$(PYTHON) -m harmonium_lab.backing.timing --fetch
	$(PYTHON) -m harmonium_lab.backing.swing_tempo

backing-l2: backing-gmd backing-wjazzd backing-jtd-tempo ## Ingestion L2 complète (GMD, WJazzD sous-ensembles, JTD par tempo)

# ── Mélodie swing (phase 019, E12) : cellules synthétisées depuis des statistiques de WJazzD ──
# make melody-measures    statistiques agrégées des solos swing : references/wjazzd-melodie/measures-melody.json
# make melody-cells       banque de cellules synthétisée (refus de toute suite de N notes d'un solo) : references/wjazzd-melodie/cells.toml
# make melody-check       [FILE=<cells.toml>] aucune suite de N notes du fichier ne figure dans un solo
# make melody-compare     mélodie générée contre WJazzD : MELODY_RUNS="--truth a.json --label nom ..." [MELODY_LEVELS="nom=2"]
MELODY_OUT ?= references/wjazzd-melodie
MELODY_SEED ?= 12
.PHONY: melody-measures melody-cells melody-check melody-compare

melody-measures: setup ## Statistiques agrégées de la mélodie des solos swing (WJazzD, ODbL) : references/wjazzd-melodie/
	$(PYTHON) -m harmonium_lab.backing.melody_measures -o $(MELODY_OUT)/measures-melody.json

melody-cells: setup ## Banque de cellules swing synthétisée, refus de copie : references/wjazzd-melodie/cells.toml
	$(PYTHON) -m harmonium_lab.backing.melody_cells --generate --seed $(MELODY_SEED) --measures $(MELODY_OUT)/measures-melody.json -o $(MELODY_OUT)/cells.toml
	$(PYTHON) -m harmonium_lab.backing.melody_cells --levels $(MELODY_OUT)/cells.toml

melody-check: setup ## Aucune suite de N notes d'un solo dans FILE (défaut : la banque générée)
	$(PYTHON) -m harmonium_lab.backing.melody_cells --check $(if $(FILE),$(FILE),$(MELODY_OUT)/cells.toml)

melody-compare: setup ## Mélodie générée vs WJazzD : MELODY_RUNS="--truth a.json --label nom ..." [MELODY_LEVELS="nom=2"]
	@test -n "$(MELODY_RUNS)" || (echo 'Usage: make melody-compare MELODY_RUNS="--truth a.json --label nom"'; exit 2)
	$(PYTHON) -m harmonium_lab.backing.melody_compare $(MELODY_RUNS) $(foreach l,$(MELODY_LEVELS),--level $(l)) \
		-o $(MELODY_OUT)/compare-melody.json --markdown

# ════════════════════════════════════════════════════════════════════

# ════════════════════════════════════════════════════════════════════
# ANALYSIS
# ════════════════════════════════════════════════════════════════════

lab-export: ## Generate MIDI+JSON from harmonium (runs Rust tests)
	cd ../harmonium && $(MAKE) test/lab-export

suite: setup ## Run full analysis suite on generated music
	@mkdir -p $(REPORTS_DIR)
	$(LAB) suite \
		-i $(GENERATED_DIR) \
		-o $(REPORTS_DIR) \
		$(if $(PROFILE),--profile $(PROFILE),)

gate: ## Run quality gate on latest reports (REPORT=path required)
	$(LAB) gate \
		--report $(REPORT) \
		$(if $(BASELINE),--baseline $(BASELINE),) \
		$(if $(MIN_COMPOSITE),--min-composite $(MIN_COMPOSITE),)

# ════════════════════════════════════════════════════════════════════
# FULL PIPELINE
# ════════════════════════════════════════════════════════════════════

pipeline: lab-export suite ## Full pipeline: generate music → analyze → report
	@echo ""
	@echo "Pipeline complete. Reports in $(REPORTS_DIR)/"

# ════════════════════════════════════════════════════════════════════
# TESTING
# ════════════════════════════════════════════════════════════════════

test: setup ## Run all Python tests
	$(VENV)/bin/pytest tests/ -v

# ════════════════════════════════════════════════════════════════════
# CLEANUP
# ════════════════════════════════════════════════════════════════════

clean: ## Remove generated reports and profiles
	rm -rf $(REPORTS_DIR)
	rm -f $(REFS_DIR)/*/profile.json

clean-all: clean ## Remove venv and all generated files
	rm -rf $(VENV) .pytest_cache __pycache__ src/harmonium_lab/__pycache__

# ════════════════════════════════════════════════════════════════════
# Phase 019, V0 : variance par chorus et par couche (references/v0-variance/)
# ════════════════════════════════════════════════════════════════════
# make v0-variance ENGINE_DIR=~/Project/bascanada/harmonium ENGINE_BIN=~/Project/bascanada/harmonium/target/release/harmonium-cli
#   16 graines × 16 chorus (`--tours`), un JSON par profil dans V0_OUT. Vérités terrain et MIDI en cache hors dépôt (V0_DIR).
#   V0_PROFILES : ids de profils du moteur ou dossiers ; V0_GRID_DIR : copie de wjazzd_swing sous une grille de 8 mesures.
.PHONY: v0-grid v0-variance
V0_DIR ?= /tmp/harmonium-019/v0
V0_GRID_DIR ?= $(V0_DIR)/wjazzd_swing_grille8
V0_SEEDS ?= 16
V0_CHORUS ?= 16
V0_OUT ?= references/v0-variance
V0_PROFILES ?= wjazzd_swing $(V0_GRID_DIR) nt_desert isaac_basement isaac_cellar isaac_burning isaac_downpour reel_quebecois

v0-grid: setup ## Copie de wjazzd_swing sous une grille utilisateur de 8 mesures : [V0_GRID_DIR=dossier]
	$(PYTHON) scripts/v0_user_grid_profile.py "$(ENGINE_DIR)/profiles/wjazzd_swing" "$(V0_GRID_DIR)"

v0-variance: setup v0-grid ## Variance par chorus : [V0_PROFILES="id|dossier ..."] [V0_SEEDS=16] [V0_CHORUS=16] [ENGINE_BIN=harmonium-cli]
	@set -e; for p in $(V0_PROFILES); do \
		$(LAB) seed-variety --profile "$$p" --seeds $(V0_SEEDS) --chorus $(V0_CHORUS) --engine-dir "$(ENGINE_DIR)" \
			$(if $(ENGINE_BIN),--engine-bin "$(ENGINE_BIN)",) --label V0 --work-dir "$(V0_DIR)/truth" \
			-o "$(V0_OUT)/$$(basename $$p).json" --markdown; \
	done

# ════════════════════════════════════════════════════════════════════
# Phase 019, V2 : variance prouvée par style (references/v2-variance/)
# ════════════════════════════════════════════════════════════════════
# make v2-variance ENGINE_DIR=~/workspace/harmonium ENGINE_BIN=<harmonium-cli compilé du même commit>
#   16 graines × 4 chorus pour chaque profil distribué (ENGINE_DIR/profiles/*), puis la même mesure sous une grille
#   utilisateur de 8 mesures pour les profils `loop` ; un JSON par mesure dans V2_OUT, tableaux et seuils par
#   `make v2-report`. ENGINE_DIR porte aussi `assets/` (le binaire est lancé depuis ce dossier).
# make v2-distance-trad CORPUS_ROOT=<corpus/ du labo> : écart au corpus des profils trad (trad-compare, comme R2-trad).
# make v2-distance-batterie ENGINE_WORKTREE=<worktree du moteur compilé en --release> : batterie des profils gmd_* et
#   wjazzd_ballad contre le GMD (scripts des comptes rendus B du moteur, `scripts/v2_distance_batterie.sh`).
.PHONY: v2-variance v2-report v2-distance-trad v2-distance-batterie
V2_DIR ?= /tmp/harmonium-019/v2
V2_OUT ?= references/v2-variance
V2_JOBS ?= 3

v2-variance: setup ## V2 : variance par style [V2_PROFILES="id ..."] [V2_JOBS=3] [V2_OUT=references/v2-variance] ENGINE_BIN=harmonium-cli
	@test -n "$(ENGINE_BIN)" || (echo "Usage: make v2-variance ENGINE_DIR=<moteur> ENGINE_BIN=<harmonium-cli>"; exit 2)
	$(PYTHON) -m harmonium_lab.v2variance collect --engine-dir "$(ENGINE_DIR)" --engine-bin "$(ENGINE_BIN)" \
		--work-dir "$(V2_DIR)/truth" --out "$(V2_OUT)" --jobs $(V2_JOBS) $(if $(V2_PROFILES),--profiles $(V2_PROFILES),)
	$(PYTHON) -m harmonium_lab.v2variance report --out "$(V2_OUT)"

v2-report: setup ## V2 : tableaux profil × critère depuis les JSON de V2_OUT (écrit summary.json)
	$(PYTHON) -m harmonium_lab.v2variance report --out "$(V2_OUT)"

v2-distance-trad: setup ## V2 : distance des profils trad à leur corpus : CORPUS_ROOT=<corpus/ du labo> ENGINE_BIN=harmonium-cli
	@test -n "$(CORPUS_ROOT)" -a -n "$(ENGINE_BIN)" || (echo "Usage: make v2-distance-trad ENGINE_DIR=<moteur> ENGINE_BIN=<harmonium-cli> CORPUS_ROOT=<corpus/>"; exit 2)
	$(PYTHON) -m harmonium_lab.v2distance trad --engine-dir "$(ENGINE_DIR)" --engine-bin "$(ENGINE_BIN)" --corpus-root "$(CORPUS_ROOT)" \
		--work-dir "$(V2_DIR)/trad" --out "$(V2_OUT)/distance-trad.json"

v2-distance-batterie: setup ## V2 : batterie des profils GMD contre le GMD : ENGINE_WORKTREE=<moteur, target/release/harmonium-cli compilé> [V2_DIR]
	@test -n "$(ENGINE_WORKTREE)" || (echo "Usage: make v2-distance-batterie ENGINE_WORKTREE=<worktree du moteur>"; exit 2)
	bash scripts/v2_distance_batterie.sh "$(ENGINE_WORKTREE)" "$(CURDIR)" "$(PYTHON)" "$(V2_DIR)/batterie"
	$(PYTHON) -m harmonium_lab.v2distance drums --dist-dir "$(V2_DIR)/batterie" --b8 "$(V2_DIR)/batterie/b8.json" \
		--out "$(V2_OUT)/distance-batterie-gmd.json"

styles-measures: setup ## S1 phase 020 : statistiques basse / comping / batterie par style (cache vérifié, bruts gitignorés)
	$(VENV)/bin/python -m harmonium_lab.styles.build --all

# ════════════════════════════════════════════════════════════════════
# Phase 021, L1 : références par sous-style afro-cubain (references/styles/afrocuban_<sous_style>.json)
# ════════════════════════════════════════════════════════════════════
# make afrocuban-measures [FETCH=1]  classement (règle : src/harmonium_lab/styles/afrocuban.py), mesures et manifestes.
#   FETCH=1 télécharge les sources absentes (extra `fetch` : pip install -e .[fetch]) ; sans lui, cache vérifié seulement.
#   Bruts : corpus/{lmd,lmd-clean,msd-genres,msd-metadata,gmd,groove2groove,iemp-css,midi-archives,extballroom,salsa-beats}/raw/
#   (liens vers ~/orca/harmonium-cache/<source>/) ; seuls manifestes, VERSION et statistiques sont versionnés.
.PHONY: afrocuban-measures
afrocuban-measures: setup ## 021/L1 : statistiques par sous-style afro-cubain [FETCH=1]
	$(VENV)/bin/python -m harmonium_lab.styles.afrocuban_build $(if $(FETCH),--fetch,)

# ── Phase 021, N1 : références par sous-groupe country (references/styles/country_<groupe>_<feel>.json, country-motifs.json) ──
# make country-measures   classe les styles Band-in-a-Box de `country_bluegrass` (règle : src/harmonium_lab/styles/country_build.py),
#   mesure chaque sous-groupe (S1) et ses motifs d'une mesure (basse : degrés, vélocités, durées par pas ; comping ; batterie).
#   Lit corpus/groove2groove/raw/ (lien vers ~/orca/harmonium-cache/, tranches de L2 reprises) ; aucun MIDI n'est versionné.
.PHONY: country-measures
country-measures: setup ## 021/N1 : statistiques par sous-groupe country
	$(VENV)/bin/python -m harmonium_lab.styles.country_build

# ── Phase 021, G4 : références par sous-style reggae (references/styles/reggae_<sous_style>.json, reggae-sous-styles.json, reggae-motifs.json) ──
# make reggae-measures [REGGAE_REFRESH=1]   classe chaque pièce `reggae` de la banque (Groove2Groove, Lakh, MidiCaps, Dubroom, RWC, GMD) par la grosse caisse
#   (règle : src/harmonium_lab/styles/reggae_build.py : one_drop, rockers, steppers), mesure chaque sous-style (S1) et ses motifs d'une mesure.
#   Lit les tranches de résultats de L2 (corpus/{lmd,groove2groove,midicaps}/raw/shards/) ; cache des pièces hors dépôt (~/orca/harmonium-cache/reggae).
.PHONY: reggae-measures
reggae-measures: setup ## 021/G4 : statistiques par sous-style reggae [REGGAE_REFRESH=1]
	$(VENV)/bin/python -m harmonium_lab.styles.reggae_build $(if $(REGGAE_REFRESH),--refresh,)
# ── Phase 021, G3 : références de `wjazzd_swing` par classe de tempo (references/styles/swing_<classe>.json, swing-classes-tempo.json) ──
# make swing-measures   répartit les pièces classées `swing` de la banque (mêmes sources que swing.json, XMIDI écartée : tempo par défaut)
#   en quatre classes de tempo (slow 90 à < 120, medium < 145, medium_up < 190, up_tempo) et les mesure (S1) ; chaque référence porte
#   `engine_variants = {sous_style: <classe>}` : `make styles-distance` la compare à des graines rendues avec `--force-variant`.
#   Reprend les tranches de L2 (corpus/<source>/raw/shards/) ; aucun MIDI n'est versionné.
.PHONY: swing-measures
swing-measures: setup ## 021/G3 : statistiques de la banque swing par classe de tempo
	$(VENV)/bin/python -m harmonium_lab.styles.swing_build

# ── Phase 021, H1 : harmonie (grilles d'accords) par style et sous-style, banque et moteur (references/styles/harmonie/) ──
# make harmony-measures [ENGINE_DIR=../harmonium] [ENGINE_BIN=…/harmonium-cli] [HARMONY_CACHE=~/orca/harmonium-cache/harmony]
#   1. lit les grilles des sources (WJazzD, POP909, GuitarSet, FiloBass, MIDI d'amateurs classés, pool afro-cubain, Chordonomicon…) et les
#      verse, reprenables et hors dépôt, dans HARMONY_CACHE (une source déjà écrite n'est pas relue : HARMONY_FORCE=1 pour refaire) ;
#   2. écrit references/styles/harmonie/<style>.json (statistiques seules, sources séparées, témoins à part) ;
#   3. mesure le moteur (16 graines × 48 mesures, sans grille utilisateur, `--force-variant` pour les sous-styles) par les MÊMES fonctions ;
#   4. regénère references/styles/harmonie/README.md (tableaux moteur ↔ référence ; propositions dans propositions.md).
HARMONY_CACHE ?= $(HOME)/orca/harmonium-cache/harmony
HARMONY_BIN ?= $(or $(ENGINE_BIN),$(ENGINE_DIR)/target/release/harmonium-cli)
.PHONY: harmony-measures
harmony-measures: setup ## 021/H1 : harmonie par style et sous-style (banque et moteur) [ENGINE_DIR=…] [ENGINE_BIN=…]
	$(PYTHON) -m harmonium_lab.styles.harmony_sources --cache "$(HARMONY_CACHE)" $(if $(HARMONY_FORCE),--force,)
	$(PYTHON) -m harmonium_lab.styles.harmony_report reference --cache "$(HARMONY_CACHE)"
	$(PYTHON) -m harmonium_lab.styles.harmony_report engine --engine-dir "$(ENGINE_DIR)" --engine-bin "$(HARMONY_BIN)"
	$(PYTHON) -m harmonium_lab.styles.harmony_report bias
	$(PYTHON) -m harmonium_lab.styles.harmony_proposals
	$(PYTHON) -m harmonium_lab.styles.harmony_report readme

# make harmony-formes : formes de blues de douze mesures (WJazzD « Blues », accords annotés) → references/styles/harmonie/formes_blues.json (021/G1)
.PHONY: harmony-formes
harmony-formes: setup ## 021/G1 : formes de blues de douze mesures mesurées sur WJazzD (traits de forme, accord par mesure)
	$(PYTHON) -m harmonium_lab.styles.harmony_formes
	$(PYTHON) -m harmonium_lab.styles.harmony_report readme

# ── Distance du généré à la banque de référence S1 (phase 021, L3) ──
# make styles-distance ENGINE_DIR=../harmonium ENGINE_BIN=../harmonium/target/release/harmonium-cli [STYLES_REFS=references/styles]
#   16 graines × 48 mesures par profil (grille du profil, puis grille utilisateur de training), hors ligne et sans audio ;
#   mêmes accumulateurs S1 que les corpus ; un JSON par profil et README.md dans STYLES_DIST_OUT. Rejouable sur une banque
#   agrandie : tout JSON de STYLES_REFS avec `profile` et `sources` est repris. STYLES_DIST_ONLY="funk swing" pour une partie.
#   Sous-styles (021) : une référence avec `engine_variants` (ou `sub_style` connu de engine_report.SUB_STYLE_GROUPS) est comparée à des
#   graines rendues avec `--force-variant groupe=nom` ; viser un moteur qui le connaît (ENGINE_DIR/ENGINE_BIN du worktree 021).
#   Couche « harmonie » (021/H1) : lue dans STYLES_REFS/harmonie/<style>.json (make harmony-measures), grille par défaut seulement.
#   STYLES_DIST_ONLY prend des noms de fichier sans .json (ex. "afrocuban afrocuban_son afrocuban_mambo").
STYLES_REFS ?= references/styles
STYLES_DIST_OUT ?= references/styles-distance
STYLES_DIST_SEEDS ?= 16
STYLES_DIST_BARS ?= 48
STYLES_DIST_JOBS ?= 3
# STYLES_DIST_NOTE : fichier Markdown ajouté en tête du README (variante de références)
STYLES_DIST_NOTE ?=

styles-distance: setup ## Distance généré ↔ banque S1 : [STYLES_REFS=references/styles] [ENGINE_BIN=harmonium-cli] [STYLES_DIST_OUT=references/styles-distance]
	$(PYTHON) -m harmonium_lab.styles.engine_report --refs "$(STYLES_REFS)" --engine-dir "$(ENGINE_DIR)" \
		$(if $(ENGINE_BIN),--engine-bin "$(ENGINE_BIN)",) --seeds $(STYLES_DIST_SEEDS) --bars $(STYLES_DIST_BARS) \
		--jobs $(STYLES_DIST_JOBS) --work-dir target/styles_distance --out "$(STYLES_DIST_OUT)" \
		$(if $(STYLES_DIST_NOTE),--note-file "$(STYLES_DIST_NOTE)",) \
		$(foreach s,$(STYLES_DIST_ONLY),--only $(s))

# ── Juge externe (phase 021, L4) ──
# make judge ENGINE_DIR=../harmonium [ENGINE_BIN=<harmonium-cli>] [JUDGE_ONLY="gmd_afrocuban:son gmd_reggae"]
#   Rend (fichier seulement, jamais de son) 16 graines × 32 mesures par (profil, sous-style) et leurs références de la banque avec la
#   MÊME chaîne (MIDI → fluidsynth → GeneralUser GS), classe avec MAEST (`genre_discogs400`, Hugging Face, cache HARMONIUM_MODEL_CACHE, défaut ~/orca/harmonium-cache/models),
#   puis écrit references/judge/<cible>.json et README.md. Reprenable : clips mis en cache dans target/judge/<moteur>/clips.
#   Prérequis : `brew install fluid-synth`, `.venv/bin/pip install -e ".[judge]"`, un `harmonium-cli` à jour (`--force-variant`).
JUDGE_OUT ?= references/judge
JUDGE_SEEDS ?= 16
JUDGE_BARS ?= 32

judge-run: setup ## Rendu + classement des clips (reprenable) : [ENGINE_DIR=…] [ENGINE_BIN=…] [JUDGE_ONLY="gmd_reggae"]
	$(PYTHON) -m harmonium_lab.judge run --engine-dir "$(ENGINE_DIR)" $(if $(ENGINE_BIN),--engine-bin "$(ENGINE_BIN)",) \
		--seeds $(JUDGE_SEEDS) --bars $(JUDGE_BARS) $(foreach s,$(JUDGE_ONLY),--only $(s))

judge-report: ## Mesures, verdicts, JSON par style et README.md depuis les clips en cache
	$(PYTHON) -m harmonium_lab.judge report --out "$(JUDGE_OUT)"

judge: judge-run judge-report ## Juge externe : rendu, classement, rapport (voir plus haut)

# ── Règle d'acceptation d'un changement de profil (phase 021, L5) ──
# make style-check PROFILE=gmd_afrocuban [VARIANTS="sous_style=mambo sous_style=son" | ALL_EXPOSED=1] \
#      ENGINE_DIR=<worktree du candidat> ENGINE_BIN=<harmonium-cli du candidat> [BASE_ENGINE_BIN=<harmonium-cli de main>]
#   Rejoue L3 (styles-distance, sous-styles par --force-variant) et L4 (judge, cibles du profil) pour le candidat ET pour la base
#   (défaut : `main` du moteur, extrait et compilé dans ~/orca/harmonium-cache/style-check ; BASE_REF=autre-ref ; BASE_ENGINE_DIR
#   et BASE_ENGINE_BIN pour un binaire déjà compilé — ses profils sont ceux de BASE_ENGINE_DIR). Règle (boucle-evaluation.md §4) :
#   échec (code 1) si une distance L3 (sous-style × grille × couche) se dégrade de plus de 0,05 ET que l'intervalle à 90 % du delta
#   (bootstrap par graine, mêmes graines des deux côtés) exclut zéro, ou si P(cible) du juge tombe sous l'intervalle à 90 % de la
#   base ; « non concluant » et « sans base » ne bloquent pas. Tableau avant/après/delta/IC90/plancher A/A/verdict sur stdout et dans
#   target/style-check/<profil>/README.md. PROFILE accepte plusieurs profils séparés par des espaces.
#   Sans VARIANTS ni ALL_EXPOSED : le profil sans variante seulement (les cibles du juge des sous-styles demandent la variante).
#   L3_SEEDS (défaut 64) et L3_BARS (défaut `air` : un air complet du profil, fin d'air lue sur le moteur ; un nombre force des mesures) :
#   taille de l'échantillon L3. Plancher de bruit A/A (deux moitiés de graines de la base, appariées par feel / sous-style / tempo) mesuré
#   à 64 graines : swing ≤ 0,021 ; funk ≤ 0,03 sauf comping (0,045) et harmonie (0,088) ; afro-cubain (moyenne des couches 0,010 à 0,055)
#   comping/harmonie 0,03–0,05 et « mise en place » jusqu'à 0,22 (sous-style son, grille utilisateur) : ces lignes sont marquées « > 0,03 »
#   dans le tableau et seul l'intervalle du delta les tranche. Coût à froid (64 graines) : swing ≈ 5 min CPU, funk ≈ 4 min, afro-cubain
#   avec ses 5 sous-styles ≈ 24 min CPU, par côté (la base est rejouée une fois par binaire) ; relancé sans changement : < 1 s.
#   PROFILES_DIR : profils du candidat si ce n'est pas <ENGINE_DIR>/profiles. Caches réutilisés (mesures L3, clips du juge,
#   rapport de chaque côté par empreinte binaire+profil) : relancer sans changement est immédiat. Mêmes prérequis que `make judge`.
STYLE_CHECK_OUT ?= target/style-check
BASE_REF ?= main

style-check: setup ## Règle d'acceptation contre main : PROFILE=id [VARIANTS="groupe=nom …"|ALL_EXPOSED=1] ENGINE_DIR=… ENGINE_BIN=… [BASE_ENGINE_BIN=…]
	@test -n "$(PROFILE)" || (echo "Usage: make style-check PROFILE=<id> [VARIANTS=\"sous_style=mambo …\"|ALL_EXPOSED=1] ENGINE_DIR=<moteur> ENGINE_BIN=<harmonium-cli> [BASE_ENGINE_BIN=<harmonium-cli>]"; exit 2)
	@$(PYTHON) -m harmonium_lab.stylecheck $(foreach p,$(PROFILE),--profile "$(p)") $(foreach v,$(VARIANTS),--variant "$(v)") \
		$(if $(ALL_EXPOSED),--all-exposed,) --engine-dir "$(ENGINE_DIR)" $(if $(ENGINE_BIN),--engine-bin "$(ENGINE_BIN)",) \
		$(if $(PROFILES_DIR),--profiles-dir "$(PROFILES_DIR)",) --base-ref "$(BASE_REF)" \
		$(if $(BASE_ENGINE_DIR),--base-engine-dir "$(BASE_ENGINE_DIR)",) $(if $(BASE_ENGINE_BIN),--base-engine-bin "$(BASE_ENGINE_BIN)",) \
		$(if $(L3_SEEDS),--l3-seeds "$(L3_SEEDS)",) $(if $(L3_BARS),--l3-bars "$(L3_BARS)",) \
		--out "$(STYLE_CHECK_OUT)"

# ── Phase 021, G2 : références de bossa par sous-style ──
# make bossa-measures   écrit references/styles/bossa_{medium,slow}.json, bossa-classification.jsonl, bossa-sous-styles.json et
#   references/styles/harmonie/bossa_{medium,slow}.json (règle de classement : src/harmonium_lab/styles/bossa_build.py ; compte rendu :
#   references/styles/bossa-sous-styles.md). Caches de L2 (`corpus/<source>/raw/`, tranches `shards/`) ; ~5 à 10 minutes.
.PHONY: bossa-measures
bossa-measures: setup ## 021/G2 : références de bossa par sous-style (bossa_medium, bossa_slow), classement par pièce, harmonie
	$(PYTHON) -m harmonium_lab.styles.bossa_build
