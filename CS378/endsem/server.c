#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <errno.h>
#include <string.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <sys/wait.h>
#include <signal.h>
#include "util.h"

#define BACKLOG 5 // how many pending connections queue will hold

void usage_and_exit(const char *errmsg, int exitval) {
  fprintf(stderr, "%s\n", errmsg);
  fprintf(stderr,"usage: server serverPort filename\n");
  exit(exitval);
}

// Function to handle get command
// Client socket fd and filename are given
// Return: 0 on success, negative value on failure
int server_handle_get_cmd(int sockfd, const char *filename) {
  /* Read file into buf */
  uint16_t filelen = read_file(filename, buf, MAXDATASIZE);
  fprintf(stderr, "Handling get cmd; Read %d bytes from local file %s\n", filelen, filename);

  char status = SUCCESS_STATUS;
  /* Write status to socket */
  if (send(sockfd, &status, 1, 0) == -1) {
    perror("send");
    return -100;
  }
  /* Write length into socket */
  uint16_t filelen_tosend = htons(filelen);
  if (send(sockfd, &filelen_tosend, 2, 0) == -1) {
    perror("send");
    return -101;
  }

  /* Write file contents into socket */
  int total_bytes_written = 0, numbytes;
  while(total_bytes_written < filelen) {
    if ((numbytes=send(sockfd, buf+total_bytes_written, filelen-total_bytes_written, 0)) == -1) {
      perror("send");
      return -102;
    }
    total_bytes_written += numbytes;
  }

  fprintf(stderr, "Sent %d bytes of file %s to client\n", total_bytes_written, filename);
}

// Function to handle put command
// Client socket fd and filename are given
// Return: 0 on success, negative value on failure
int server_handle_put_cmd(int sockfd, const char *filename) {
  int ret;
  /* Read filelen from socket */

  /* Read file contents from server into buf */

  /* Write file contents */

  /* Write status to socket */

  return ret;
}

int main(int argc, char *argv[]) {
  int sockfd, new_fd; // listen on sock_fd, new connection on new_fd
  struct sockaddr_in my_addr; // my address information
  struct sockaddr_in their_addr; // client's address information
  int sin_size;
  int serverPort;
  const char *filename;

  /* Get command line arguments */
  if (argc != 3) usage_and_exit("Incorrect number of command line args", 1);
  serverPort = atoi(argv[1]); // assumed to be valid port number
  filename = argv[2]; // assumed to be a valid filename

  /* Get socket, bind, listen */
  if ((sockfd = socket(AF_INET, SOCK_STREAM, 0)) == -1) {
    perror("socket");
    exit(1);
  }
  my_addr.sin_family = AF_INET; // host byte order
  my_addr.sin_port = htons(serverPort); // short, network byte order
  my_addr.sin_addr.s_addr = INADDR_ANY; // automatically fill with my IP
  bzero(&(my_addr.sin_zero), 8);  // zero the rest of the struct
  if (bind(sockfd, (struct sockaddr *)&my_addr, sizeof(struct sockaddr)) == -1) {
    perror("bind");
    exit(1);
  }
  if (listen(sockfd, BACKLOG) == -1) {
    perror("listen");
    exit(1);
  }
  fprintf(stderr, "Waiting on port %d for incoming connections\n", serverPort);

  // The main accept() loop
  // Process one client connection after another
  for(;;) { // main accept() loop
    // Accept connection
    printf("server: got connection from %s:%d\n", "" /* Fill args here */);

    // Read command from client

    // Handle command by calling above functions suitably

    // Done with this client now -- close socket

  }
  return 0;
}
