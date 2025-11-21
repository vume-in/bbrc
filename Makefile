container_runtime = docker

build:
	$(container_runtime) build --target=export -o . .