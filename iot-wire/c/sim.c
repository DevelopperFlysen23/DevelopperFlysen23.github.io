/*
 * sim.c - Simulates packet transmission across the iot-wire netlist.
 *
 * Packets declared with "PACKET <src> <dst> <payload>" in the netlist are
 * routed hop-by-hop over the nets that connect nodes. Each hop prints a
 * transmit/ack pair. A packet is delivered only if a contiguous path of
 * nets exists from src to dst (a simple BFS over the connection graph).
 *
 * Build:  cc -std=c99 -O2 -o sim sim.c
 * Run:    ./sim sample.net
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_NODES  64
#define MAX_NETS   64
#define MAX_PKTS   64

typedef struct { char id[32]; char type[32]; } node_t;
typedef struct { char id[32]; int a, b; } net_t;     /* endpoints index nodes */
typedef struct { char src[32]; char dst[32]; char payload[128]; } pkt_t;

static node_t nodes[MAX_NODES];
static int    node_count = 0;
static net_t  nets[MAX_NETS];
static int    net_count = 0;
static pkt_t  pkts[MAX_PKTS];
static int    pkt_count = 0;

static int node_idx(const char *id) {
    for (int i = 0; i < node_count; i++)
        if (strcmp(nodes[i].id, id) == 0) return i;
    return -1;
}

static int tokenize(char *line, char toks[][64], int maxtok) {
    int n = 0;
    char *p = strtok(line, " \t\r\n");
    while (p && n < maxtok) { strcpy(toks[n++], p); p = strtok(NULL, " \t\r\n"); }
    return n;
}

static void parse_line(char *line) {
    char toks[32][64];
    int n = tokenize(line, toks, 32);
    if (n == 0 || toks[0][0] == '#') return;

    if (strcmp(toks[0], "NODE") == 0 && n >= 2) {
        if (node_count >= MAX_NODES) { fprintf(stderr, "too many nodes\n"); exit(1); }
        strcpy(nodes[node_count].id, toks[1]);
        strcpy(nodes[node_count].type, n >= 3 ? toks[2] : "UNKNOWN");
        node_count++;
        return;
    }
    if (strcmp(toks[0], "NET") == 0 && n >= 4) {
        int a = node_idx(toks[2]), b = node_idx(toks[3]);
        if (a < 0 || b < 0) { fprintf(stderr, "net %s references unknown node\n", toks[1]); exit(1); }
        if (net_count >= MAX_NETS) { fprintf(stderr, "too many nets\n"); exit(1); }
        strcpy(nets[net_count].id, toks[1]);
        nets[net_count].a = a; nets[net_count].b = b;
        net_count++;
        return;
    }
    if (strcmp(toks[0], "PACKET") == 0 && n >= 4) {
        if (pkt_count >= MAX_PKTS) { fprintf(stderr, "too many packets\n"); exit(1); }
        strcpy(pkts[pkt_count].src, toks[1]);
        strcpy(pkts[pkt_count].dst, toks[2]);
        /* payload may be quoted; strip surrounding quotes */
        char *pl = toks[3];
        if (pl[0] == '"') { pl++; pl[strcspn(pl, "\"")] = 0; }
        strcpy(pkts[pkt_count].payload, pl);
        pkt_count++;
        return;
    }
}

/* BFS path of node indices from -> to, returns 1 if reachable. */
static int path_exists(int from, int to) {
    if (from == to) return 1;
    char seen[MAX_NODES] = {0};
    int queue[MAX_NODES]; int head = 0, tail = 0;
    queue[tail++] = from; seen[from] = 1;
    while (head < tail) {
        int cur = queue[head++];
        for (int e = 0; e < net_count; e++) {
            int nb = -1;
            if (nets[e].a == cur) nb = nets[e].b;
            else if (nets[e].b == cur) nb = nets[e].a;
            if (nb >= 0 && !seen[nb]) {
                if (nb == to) return 1;
                seen[nb] = 1; queue[tail++] = nb;
            }
        }
    }
    return 0;
}

static void transmit(const pkt_t *p) {
    int s = node_idx(p->src), d = node_idx(p->dst);
    if (s < 0 || d < 0) { printf("[DROP] bad endpoint %s->%s\n", p->src, p->dst); return; }
    printf("[PKT] %s -> %s : \"%s\"\n", p->src, p->dst, p->payload);
    if (!path_exists(s, d)) {
        printf("      [NACK] no path %s->%s\n", p->src, p->dst);
        return;
    }
    printf("      [TX]  %s drives net toward %s\n", p->src, p->dst);
    printf("      [RX]  %s receives frame\n", p->dst);
    printf("      [ACK] %s <- %s ok\n", p->src, p->dst);
}

int main(int argc, char **argv) {
    const char *path = (argc > 1) ? argv[1] : "sample.net";
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); return 1; }
    char line[512];
    while (fgets(line, sizeof(line), f)) parse_line(line);
    fclose(f);

    printf("=== Simulation (%d nodes, %d nets, %d packets) ===\n",
           node_count, net_count, pkt_count);
    for (int i = 0; i < pkt_count; i++) transmit(&pkts[i]);
    return 0;
}
