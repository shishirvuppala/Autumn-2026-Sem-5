// Program to receive UDP packets on a given port
// Bhaskaran Raman, br@cse.iitb.ac.in, 25 Mar 2018

#include <stdio.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
#include <netdb.h>
#include <stdlib.h>
#include <netinet/in.h>
#include <string.h>
#include <arpa/inet.h>

//#define PORT 2000
#define MAXSIZE 4096

/* Print usage of program */
void usage(char *progname) {
  fprintf(stderr, "%s <recvPort>\n",
	  progname);
} // End usage()

int main(int argc, char *argv[]) {
	
  /* The socket descriptor */
  int sock_fd;
  /* To bind */
  struct sockaddr_in my_addr;
  /* From address */
  struct sockaddr_in from_addr;
  int from_addr_len = sizeof(struct sockaddr);
  /* Node from which packet was received */
  char from_host[256];
  /* Node from which packet was received */
  struct in_addr from_ip;
  /* Port on which to receive packets */
  int recv_port = -1;
  /* The bytes to send (dummy content) */
  char buf[MAXSIZE];

   /* Get command-line arguments */
  if(argc != 2) { usage(argv[0]); exit(1); }
  recv_port = atoi(argv[1]);

  /* socket */
  sock_fd = socket(PF_INET, SOCK_DGRAM, getprotobyname("udp")->p_proto);
  if(sock_fd < 0) { perror("socket failed"); exit(20); }
  fprintf(stderr, "socket successful\n");

  /* bind */
  my_addr.sin_family = AF_INET;
  my_addr.sin_port = htons(recv_port);
  my_addr.sin_addr.s_addr = INADDR_ANY;
  memset(&(my_addr.sin_zero), 0, sizeof(my_addr.sin_zero));
  int res = bind(sock_fd, (struct sockaddr *)&my_addr, sizeof(struct sockaddr));
  if (res < 0) {
    perror("bind");
    exit(2);
  }

  res = recvfrom(sock_fd, (void *)buf, MAXSIZE, 0, (struct sockaddr *)&from_addr, &from_addr_len);
  if(res < 0) {
    perror("recvfrom");
  } else {
    printf("recvfrom success\n");
    printf("Received %d bytes from %s:%d\n", res, inet_ntoa(from_addr.sin_addr), ntohs(from_addr.sin_port));
  }

} // End main()























