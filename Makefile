.PHONY: help setup lint data render validate all clean docker-build docker-run ci-local

ENV_NAME := paraview-training
CONDA_RUN := conda run --no-capture-output -n $(ENV_NAME)
PVPYTHON := $(CONDA_RUN) pvpython
PYTHON := $(CONDA_RUN) python

help:
	@echo "Targets:"
	@echo "  setup        Create conda env from environment.yml"
	@echo "  lint         Run ruff on Python sources"
	@echo "  data         Generate synthetic VTK datasets"
	@echo "  render       Run headless ParaView pipelines"
	@echo "  validate     Check outputs against golden tolerances"
	@echo "  all          data + render + validate"
	@echo "  docker-build Build reproducible ParaView image"
	@echo "  docker-run   Run full pipeline inside Docker"
	@echo "  ci-local     lint + all (mirrors CI)"
	@echo "  clean        Remove generated data and outputs"

setup:
	conda env create -f environment.yml || conda env update -f environment.yml -n $(ENV_NAME)

lint:
	$(CONDA_RUN) ruff check examples scripts

data:
	$(PYTHON) examples/01_channel_flow/generate_data.py
	$(PYTHON) examples/02_temporal_slices/generate_data.py
	$(PYTHON) examples/03_fea_stress_panel/generate_data.py

render:
	$(PVPYTHON) examples/01_channel_flow/visualize.py
	$(PVPYTHON) examples/02_temporal_slices/visualize.py
	$(PVPYTHON) examples/03_fea_stress_panel/visualize.py

validate:
	$(PYTHON) scripts/validate_outputs.py

all: data render validate

clean:
	rm -rf outputs data/*.vtu data/*.pvd data/temporal

docker-build:
	docker build -t paraview-training:local .

docker-run:
	docker run --rm -v "$(PWD):/workspace" -w /workspace paraview-training:local make all

ci-local: lint all
