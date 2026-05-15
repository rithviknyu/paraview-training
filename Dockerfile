# Reproducible headless ParaView environment for CI and portfolio demos.
FROM condaforge/mambaforge:24.9.2-0

WORKDIR /workspace

COPY environment.yml .
RUN mamba env create -f environment.yml \
    && mamba clean -afy

ENV PATH=/opt/conda/envs/paraview-training/bin:$PATH

COPY . .

# Default: full pipeline (data → render → validate)
CMD ["bash", "-lc", "make all"]
