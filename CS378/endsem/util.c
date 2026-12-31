#include <stdio.h>
#include "util.h"

char buf[MAXDATASIZE];

// Write filelen bytes to given filename from buf
int write_file(const char *filename, void *buf, int filelen) {
  FILE *fp = fopen(filename, "w");
  if(fp == NULL) {
    perror("fopen");
    return -6;
  }
  int num_bytes_written = fwrite(buf, 1, filelen, fp);
  if(num_bytes_written != filelen) {
    perror("fwrite");
    fclose(fp);
    return -7;
  }
  fclose(fp);
  return 0;
}

// Read at most maxlen bytes from given filename and return in buf of given maxlen
// Return number of bytes read; negative value of failure
int read_file(const char *filename, void *buf, int maxlen) {
  FILE *fp = fopen(filename, "r");
  if(fp == NULL) {
    perror("fopen");
    return -8;
  }
  int num_bytes_read = fread(buf, 1, maxlen, fp);
  if(num_bytes_read < 0) {
    perror("fread");
  }
  fclose(fp);
  return num_bytes_read;
}
