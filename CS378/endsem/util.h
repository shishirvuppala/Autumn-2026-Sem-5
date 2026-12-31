#ifndef UTIL_H
#define UTIL_H

#define GET_CMD 'g'
#define PUT_CMD 'p'
#define SUCCESS_STATUS 's'
#define ERROR_STATUS 'e'

#define MAXDATASIZE 65535

extern char buf[MAXDATASIZE];

// Write filelen bytes to given filename from buf
extern int write_file(const char *filename, void *buf, int filelen);

// Read at most maxlen bytes from given filename and return in buf of given maxlen
// Return number of bytes read; negative value of failure
extern int read_file(const char *filename, void *buf, int maxlen);


#endif
