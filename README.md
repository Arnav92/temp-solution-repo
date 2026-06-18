# CommonRoad Motion Planning Competition

This repository serves as the main workspace of the CommonRoad Motion Planning Competition. It provides a template for developing and testing motion planners locally, as well as for building the required Docker image for submission to CommonRoad. The following guide outlines the necessary steps to set up the development environment, build your planner, and package it for evaluation.

## 1. Installation

To get started quickly, we recommend using a [local environment with Anaconda](#11-setting-up-a-local-development-environment) as the development environment for debugging and testing the motion planner.

### 1.1 Setting Up a Local Development Environment

1. Clone the [commonroad-docker-submission](https://gitlab.lrz.de/tum-cps/commonroad-docker-submission) repository:

```shell
git clone https://gitlab.lrz.de/tum-cps/commonroad-docker-submission

```

2. Create a new environment using Anaconda:
```shell
conda create -n cr python=3.9 -y
conda activate cr
```

3. Install the required dependencies:
```shell
cd commonroad-docker-submission
pip install -e .
```
After installing via `pyproject.toml`, you can directly import the packages `commonroad_rp`, `planner`, `simulation` in your code.


4. Install the system dependency (FFmpeg)
This project requires FFmpeg for saving animations.
- If you are using Conda, you can install FFmpeg with:
```shell
conda install -c conda-forge ffmpeg -y
```

After completing these steps, your environment will be fully prepared to run the tutorials and examples.

### 1.2 Building and Testing with Docker


For general information regarding Docker and its installation, please have a look at the [getting started guide for docker](https://docs.docker.com/get-started/) and some helpful tips for [writing dockerfiles](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/).

1. Build the Docker image:
```shell
cd commonroad-docker-submission
docker build -t <tag_of_image> .
```

### 1.3 Developing with Dev Container (optional)

If you encounter unexpected issues during the setup described in Section 1.1, you may consider using a Dev Container as an alternative.

We recommend using **Visual Studio Code** with the **Dev Containers** extension. To open the project in a container:

1. Launch the **Command Palette**:
   - `Ctrl/Cmd + Shift + P`

2. Run the following command:
   ```text
   > Dev Containers: Reopen in Container
Once the container starts successfully, you should see `Dev Container: CommonRoad Motion Planning` in the bottom-left corner of the VS Code window.

## 2. Planner Implementation 

In this repository, we provide a set of tutorials based on Jupyter Notebooks to help participants quickly and effectively understand the fundamental commands of CommonRoad and the objectives of this competition.

The tutorial files can be found in the ```/tutorials``` folder, with the following content:

1. ```01_CR_io.ipynb```: Demonstrates the usage of CommonRoad Input-Output functionalities, including reading and writing .xml scenario files.
2. ```02_CR_planner.ipynb```: Demonstrates the usage of [SUMO](https://sumo.dlr.de/docs/index.html) and the reading and writing of interactive scenarios.  Additionally, we provide a sample planner as a reference to illustrate the competition's goals and the code participants are expected to implement. This notebook also includes visualization of planned solutions, feasibility validation of the trajectories, and the application of cost functions for evaluating solution quality.

## 3. Scenario Downloading and Planner Testing
As described in the [competition homepage](https://commonroad.in.tum.de/competition/2024/announcement), there are two phases during the competition. In Phase I, we provide a set of downloadable non-interactive and interactive scenarios for participants to develop and test their planners. You can find the download [links](https://nextcloud.in.tum.de/index.php/s/KMn9QHyakHJSm2C) here. You can use these scenarios for local development and testing.


## 4. Submission of Phase II
### Overview: How it works

In Phase II, your submission will be evaluated on a set of unseen scenarios. To participate, you must build a Docker image containing your motion planner and submit the image link. Our evaluation server will automatically pull the Docker image and run your planner on the test scenarios.

1. Previously **unknown scenarios** are mounted to the docker container when executing on the server. The scenarios are accessible to the container under the remote folder `commonroad/scenarios`.
2. When running the container, the **motion planner** has to solve the scenarios under the remote folder `commonroad/scenarios` (You can use demo scenarios in the local folder `/demo` for local testing and development.) A dummy script that iterates through the scenarios can be found in this repository under `/planner/__main__.py`. It uses a scenario iterator that returns the path of the scenario folder of each interactive scenario.
3. For both open-loop and interactive/closed-loop planning, you should implement your motion planner inside the `student_planner.py` file in the root of the repository. Building and testing locally remains the same, but you only need to provide your implementation in `student_planner.py`.
4. The trajectory driven by the motion planner is then written as a CommonRoad **solution XML file** to the remote folder `commonroad/solutions`.

### Create a Dockerfile

This repository includes a template `Dockerfile` that builds upon a pre-configured base image available at `gitlab.lrz.de:5005/tum-cps/commonroad-docker-submission/base`. 

The `Dockerfile` used to create this base image can be found at `/base/Dockerfile`.
The base image comes with essential tools pre-installed, including `SUMO` and the `drivability checker`. While the drivability checker can be removed if not needed, `SUMO` is required for executing interactive scenarios.

As a user, you don’t need to modify this file, as you can directly pull and use the image in your own Dockerfile — just as shown in the template Dockerfile in the root of this repository, using `FROM gitlab.lrz.de:5005/tum-cps/commonroad-docker-submission/base:crcomp24`. You are encouraged to build your own planner image on top of the provided base image, using the template Dockerfile as a reference. Of course, if you decide to customize the base image (e.g., by removing the drivability checker), you should not use `FROM gitlab.lrz.de:5005/tum-cps/commonroad-docker-submission/base`.
Instead, include the modified base configuration directly in your own Dockerfile and build the image from scratch.

No matter how you structure your Dockerfile, you must use `ENTRYPOINT` to run your planner. This ensures that the container automatically starts the planner when executed.
```Dockerfile
ENTRYPOINT ["python3", "/commonroad/planner"]
```
Please refrain from using `CMD` because this command might be overwritten by external commands when running the container.

### Template
A template for motion planning and generating solutions is provided in `planner/__main__.py`, and it already contains a scenario iterator that iterates through all scenario files under `/commonroad/scenarios/` and write solution files to `/commonroad/solutions/`. There are two separate iterators for non-interactive and interactive scenarios. Which of the iterators needs to be used depends on the competition. Please only write solution files to `/commonroad/solutions/`, since all files in this folder will be uploaded to the evaluation system once the container exits.

### Build and test the docker image locally
Before submitting the image to the CommonRoad server, we suggest testing the container locally using some training scenario files.

The container can be built using the command

```bash
cd commonroad-docker-submission
docker build -t <tag_of_image> .
```

This will copy the `planner/` and `simulation/` folders into the image (you can refer to `Dockerfile`). You should replace `<tag_of_image>` with a valid tag for docker image. We suggest using the format `usernameDockerhub/plannerName:versionID`, where `usernameDockerhub` is your username on [Docker Hub](https://hub.docker.com/) (since the docker image should later be pushed to Docker Hub), and `versionID` specifies the version of your planner. An example could be

```bash
docker build -t usernameDockerhub/dummy:0.1 .
```

If you haven't implemented your own planner yet, this command builds an image with an example planner from this repository versioned 0.1.

Before running the image, you can put some training scenario files in the local folder `$(pwd)/demo` which will be mounted to the image via the argument `-v`. The command for running the image with the mounted scenario and solution folders is:

```bash
docker run \
    --rm \
    -v $(pwd)/demo:/commonroad/scenarios \
    -v $(pwd)/solutions:/commonroad/solutions
    usernameDockerhub/dummy:0.1
```
After running, the container is removed automatically due to `--rm` and the solution will be accessible in the local folder `$(pwd)/solutions`.

During development, we can also run the container without building every time after making changes locally. Simply mount planner related files as follows:

```bash
docker run \
    --rm \
    -v $(pwd)/demo:/commonroad/scenarios \
    -v $(pwd)/solutions:/commonroad/solutions \
    -v $(pwd)/planner:/commonroad/planner \ # for both open and close loop-planning
    -v $(pwd)/simulation:/commonroad/simulation \ # only for close-loop planning
    usernameDockerhub/dummy:0.1
```

This will mount your local folders for scenarios, solutions, and motion planner (which is integrated in `simulations.py` in case of close-loop planning) to the container. Note that you should rebuild an image after finalizing your development before submitting to the Docker Hub in the next section.


### Submit docker image
Before submitting your Docker image on the CommonRoad competition page, you should push your image to Docker Hub. And before that, make sure that the image contains your latest planner (this can be achieved by rebuilding the image). To push the image to [Docker Hub](https://hub.docker.com/), use the following commands:

```bash
docker login
docker push <tag_of_image>
```
**You may need to first manually create the Docker repository if it is your first time to push the image.**

**Since images on Docker Hub are public by default, you should choose a generic name so that it cannot be found easily by other competitors.**

The image can now be submitted to a CommonRoad challenge that accepts docker submissions.
The image needs to be submitted in the format `usernameDockerhub/tag` where usernameDockerhub is the username on [docker hub](https://hub.docker.com/) and `tag` is the name of the image.  We strongly suggest to use tags to keep an overview of your submissions and to verify whether the image can be pulled using the submitted URL. Submissions from private docker repositories are currently not supported.

### Information to consider

- The number of available cores on the server is limited. Furthermore, the max. computation time per docker submission is limited and only solutions evaluated until the timeout are considered. Check the competition page for the latest numbers. 
- All ports of the container are blocked and access to the Internet is not possible.
