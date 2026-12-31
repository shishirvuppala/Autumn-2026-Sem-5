#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <errno.h>
#include <string.h>
#include <netdb.h>
#include <sys/types.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <arpa/inet.h>
#include "util.h"

void usage_and_exit(const char *errmsg, int exitval) {
  fprintf(stderr, "%s\n", errmsg);
  fprintf(stderr,"usage: client g/p file serverIP serverPort\n");
  exit(exitval);
}

// Function to handle get command
// socket fd and filename are given
// Return: 0 on success, negative value on failure
int client_handle_get_cmd(int sockfd, const char *filename) {
  int numbytes=-1;
  char cmd = GET_CMD;
  /* Send get command */
  if (send(sockfd, &cmd, 1, 0) == -1) {
    perror("send");
    return -1;
  }
  /* Receive status code */
  char status_code;
  if ((numbytes=recv(sockfd, &status_code, 1, 0)) == -1) {
    perror("recv");
    return -2;
  }
  if(status_code == ERROR_STATUS) {
    fprintf(stderr, "Error status received from server");
    return -3;
  }
  if(status_code != SUCCESS_STATUS) {
    fprintf(stderr, "Unknown status received from server");
    return -4;
  }

  /* Get length of file */
  uint16_t filelen;
  if ((numbytes=recv(sockfd, &filelen, 2, 0)) == -1) {
    perror("recv");
    return -5;
  }
  filelen = ntohs(filelen);

  /* Read file contents */
  int total_bytes_read = 0;
  while(total_bytes_read < filelen) {
    if ((numbytes=recv(sockfd, buf+total_bytes_read, filelen-total_bytes_read, 0)) == -1) {
      perror("recv");
      return -5;
    }
    total_bytes_read += numbytes;
  }

  /* Write file contents */
  int ret = write_file(filename, buf, filelen);

  fprintf(stderr, "Got %d bytes from server, wrote to local file %s\n", filelen, filename);
  return ret;
}

// Function to handle put command
// socket fd and filename are given
// Return: 0 on success, negative value on failure
int client_handle_put_cmd(int sockfd, const char *filename) {

  /* Read file contents */

  /* Send put command */

  /* Send file length */

  /* Send file contents */

  fprintf(stderr, "Sent %d bytes to server from local file %s\n", "" /* Fill args here */);
  return 0;
}

int main(int argc, char *argv[]) {
  int sockfd=-1, serverPort=-1;
  char cmd='\0';
  char *serverIP, *filename;
  struct sockaddr_in server_addr; // server's address information

  /* Get command line arguments */
  if (argc != 5) usage_and_exit("Incorrect number of command line args", 1);

  if(strlen(argv[1]) != 1) usage_and_exit("Command should be g for get and p for put", 2);
  cmd = argv[1][0];
  if(cmd != GET_CMD && cmd != PUT_CMD)
    usage_and_exit("Command should be g for get and p for put", 3);

  filename = argv[2]; // assume it is a valid filename
  serverIP = argv[3];
  serverPort = atoi(argv[4]); // assume arg is a valid int
  
  /* Socket call */
  if ((sockfd = socket(AF_INET, SOCK_STREAM, 0)) == -1) {
    perror("socket");
    exit(1);
  }

  /* Connect call */
  server_addr.sin_family = AF_INET;  // host byte order
  server_addr.sin_port = htons(serverPort); // short, network byte order
  server_addr.sin_addr.s_addr = inet_addr(serverIP);
  bzero(&(server_addr.sin_zero), 8);  // zero the rest of the struct
  if (connect(sockfd, (struct sockaddr *)&server_addr,
	      sizeof(struct sockaddr)) == -1) {
    perror("connect");
    exit(1);
  }

  int ret_val;
  if(cmd == GET_CMD) ret_val = client_handle_get_cmd(sockfd, filename);
  else if(cmd == PUT_CMD) ret_val = client_handle_put_cmd(sockfd, filename);
  else usage_and_exit("Unknown command", 4);

  // Can close socket and return after just one request
  close(sockfd);
  return ret_val;
}
