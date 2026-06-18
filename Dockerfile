FROM gitlab.lrz.de:5005/tum-cps/commonroad-docker-submission/base:crcomp24

WORKDIR /commonroad/

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# First install only the project dependencies and exclude the project itself.
# This is done before mounting the source files, to ensure effective layer caching.
COPY pyproject.toml /commonroad/
RUN poetry install --no-interaction --no-ansi --no-root

COPY commonroad_rp /commonroad/commonroad_rp
COPY simulation /commonroad/simulation
COPY planner /commonroad/planner

# Now install only the project and no dependencies, since they were already installed.
RUN poetry install --no-interaction --no-ansi --only-root

# Start the planner through poetry, since the python venv is managed by poetry.
ENTRYPOINT ["poetry", "run", "python", "/commonroad/planner"]
