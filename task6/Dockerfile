FROM --platform=linux/amd64 python:3.10-slim@sha256:6ff506466f8b1e981719b468cc0023b8ef000b983cdec0eafe119d01f379e31d

ENV DEBIAN_FRONTEND=noninteractive \
    MAMBA_ROOT_PREFIX=/opt/micromamba \
    PATH="/opt/dockenv/bin:${PATH}" \
    PYMOL_PYTHON=/opt/render/bin/python \
    OMP_NUM_THREADS=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg

RUN apt-get update && apt-get install -y --no-install-recommends \
        bzip2 \
        ca-certificates \
        libgl1 \
        libstdc++6 \
        wget \
    && rm -rf /var/lib/apt/lists/*

RUN wget -q https://conda.anaconda.org/conda-forge/linux-64/micromamba-2.10.0-0.tar.bz2 -O /tmp/micromamba.tar.bz2 \
    && echo "9a97976244929bbae28fb1fae504e74a3e7e6d1932870e3a03321f01b7fbd07b  /tmp/micromamba.tar.bz2" | sha256sum -c - \
    && tar -xjf /tmp/micromamba.tar.bz2 -C /usr/local/bin --strip-components=1 bin/micromamba \
    && rm /tmp/micromamba.tar.bz2

COPY conda-linux-64.lock /tmp/conda-linux-64.lock
RUN micromamba create -y -p /opt/dockenv --file /tmp/conda-linux-64.lock \
    && micromamba clean --all --yes \
    && rm /tmp/conda-linux-64.lock

COPY requirements.txt /tmp/requirements.txt
RUN /opt/dockenv/bin/pip install --no-cache-dir -r /tmp/requirements.txt \
    && /opt/dockenv/bin/python -c "import rdkit, openbabel, plip, meeko, py3Dmol, nbconvert" \
    && /usr/local/bin/python -m venv /opt/render \
    && /opt/render/bin/pip install --no-cache-dir pymol-open-source==3.2.0a0 numpy==2.2.6 \
    && /opt/render/bin/python -c "from pymol import cmd; print(cmd.get_version())"

WORKDIR /workspace/task6
CMD ["bash", "-c", "chmod +x vina && jupyter nbconvert --to notebook --execute docking.ipynb --output docking_executed.ipynb --ExecutePreprocessor.timeout=600"]
