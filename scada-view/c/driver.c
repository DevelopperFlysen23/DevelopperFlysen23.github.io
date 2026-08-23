/* Minimal PLC driver stub.
 * Connects to a Modbus-TCP-like server over a TCP socket, reads and writes
 * holding registers, and exercises the data exchange. Standard library only.
 * Compile with: gcc -O2 -std=c11 driver.c -o driver
 */

#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define SERVER_IP "127.0.0.1"
#define SERVER_PORT 502
#define UNIT_ID 1

static int g_sock = -1;

static int connect_server(const char *ip, int port) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) {
        perror("socket");
        return -1;
    }
    struct sockaddr_in addr;
    memset(&addr, 0, sizeof(addr));
    addr.sin_family = AF_INET;
    addr.sin_port = htons((uint16_t)port);
    if (inet_pton(AF_INET, ip, &addr.sin_addr) != 1) {
        perror("inet_pton");
        close(fd);
        return -1;
    }
    if (connect(fd, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        perror("connect");
        close(fd);
        return -1;
    }
    return fd;
}

/* Build a Modbus Read Holding Registers (0x03) request frame. */
static int build_read_request(unsigned short tx_id, unsigned short start,
                              unsigned short count, unsigned char *out) {
    unsigned char pdu[5];
    pdu[0] = 0x03;                       /* function code */
    pdu[1] = (unsigned char)(start >> 8);
    pdu[2] = (unsigned char)(start & 0xFF);
    pdu[3] = (unsigned char)(count >> 8);
    pdu[4] = (unsigned char)(count & 0xFF);

    unsigned short length = 1 + 5;       /* unit id + pdu */
    int off = 0;
    out[off++] = (unsigned char)(tx_id >> 8);
    out[off++] = (unsigned char)(tx_id & 0xFF);
    out[off++] = 0x00;                   /* protocol id */
    out[off++] = 0x00;
    out[off++] = (unsigned char)(length >> 8);
    out[off++] = (unsigned char)(length & 0xFF);
    out[off++] = UNIT_ID;
    memcpy(out + off, pdu, sizeof(pdu));
    off += (int)sizeof(pdu);
    return off;
}

static int write_register(int fd, unsigned short tx_id,
                          unsigned short addr, unsigned short value) {
    unsigned char frame[12];
    int off = 0;
    frame[off++] = (unsigned char)(tx_id >> 8);
    frame[off++] = (unsigned char)(tx_id & 0xFF);
    frame[off++] = 0x00;
    frame[off++] = 0x00;
    frame[off++] = 0x00;
    frame[off++] = 0x06;                 /* length: unit + 5 pdu bytes */
    frame[off++] = UNIT_ID;
    frame[off++] = 0x06;                 /* Write Single Register */
    frame[off++] = (unsigned char)(addr >> 8);
    frame[off++] = (unsigned char)(addr & 0xFF);
    frame[off++] = (unsigned char)(value >> 8);
    frame[off++] = (unsigned char)(value & 0xFF);
    if (write(fd, frame, off) != off) {
        perror("write");
        return -1;
    }
    unsigned char resp[12];
    if (read(fd, resp, sizeof(resp)) != sizeof(resp)) {
        perror("read");
        return -1;
    }
    return 0;
}

int main(void) {
    g_sock = connect_server(SERVER_IP, SERVER_PORT);
    if (g_sock < 0) {
        return EXIT_FAILURE;
    }

    unsigned char req[12];
    int n = build_read_request(1, 0, 4, req);
    if (write(g_sock, req, n) != n) {
        perror("write");
        close(g_sock);
        return EXIT_FAILURE;
    }
    unsigned char resp[256];
    int got = (int)read(g_sock, resp, sizeof(resp));
    if (got <= 0) {
        perror("read");
        close(g_sock);
        return EXIT_FAILURE;
    }
    printf("read %d bytes from server\n", got);

    if (write_register(g_sock, 2, 0, 1234) == 0) {
        printf("wrote register 0 = 1234\n");
    }

    close(g_sock);
    return EXIT_SUCCESS;
}
