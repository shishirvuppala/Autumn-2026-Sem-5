all: client server

client: client.o util.o
	gcc -o client client.o util.o

server: server.o util.o
	gcc -o server server.o util.o

%.o: %.c
	gcc -c $< -o $@

