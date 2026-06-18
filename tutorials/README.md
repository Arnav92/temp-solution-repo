

## Installation


### Clone the Submission Repo
```shell
git clone https://gitlab.lrz.de/tum-cps/commonroad-docker-submission

```

### Create the development environment 
```shell
conda create -n CR python=3.8
```

### Install the dependence
```shell
conda activate CR
cd commonroad-docker-submission

pip install -r requirements.txt
```

### Install interactive scenarios
```shell
cd commonroad-interactive-scenarios

bash install.sh -e CR --sumo
```

