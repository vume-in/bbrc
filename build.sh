# Generates the routing-server binary in the out dir
# using a multi-stage Dockerfile
docker build --target=export -o . .
