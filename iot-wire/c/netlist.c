/*
 * netlist.c - Parses the iot-wire netlist text format and prints the
 * connection graph (nodes, pins, nets and which pins they join).
 *
 * Build:  cc -std=c99 -O2 -o netlist netlist.c
 * Run:    ./netlist sample.net
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_NODES   64
#define MAX_NETS    64
#define MAX_PINS    8
#define MAX_TOK     256

typedef struct {
    char id[32];
    char type[32];
    int  pin_count;
    char pins[MAX_PINS][32];
} node_t;

typedef struct {
    char id[32];
    int  term_count;
    char terms[MAX_PINS * 4][64]; /* "NODE.pin" strings */
} net_t;

static node_t nodes[MAX_NODES];
static int    node_count = 0;
static net_t  nets[MAX_NETS];
static int    net_count = 0;

static node_t *find_node(const char *id) {
    for (int i = 0; i < node_count; i++)
        if (strcmp(nodes[i].id, id) == 0)
            return &nodes[i];
    return NULL;
}

/* Split a line into whitespace separated tokens. */
static int tokenize(char *line, char toks[MAX_TOK][64], int maxtok) {
    int n = 0;
    char *p = strtok(line, " \t\r\n");
    while (p && n < maxtok) {
        strcpy(toks[n++], p);
        p = strtok(NULL, " \t\r\n");
    }
    return n;
}

static void parse_line(char *line) {
    char toks[MAX_TOK][64];
    int n = tokenize(line, toks, MAX_TOK);
    if (n == 0 || toks[0][0] == '#')
        return;

    if (strcmp(toks[0], "NODE") == 0 && n >= 3) {
        if (node_count >= MAX_NODES) { fprintf(stderr, "too many nodes\n"); exit(1); }
        node_t *nd = &nodes[node_count++];
        strcpy(nd->id, toks[1]);
        strcpy(nd->type, toks[2]);
        nd->pin_count = 0;
        for (int i = 3; i < n && nd->pin_count < MAX_PINS; i++)
            strcpy(nd->pins[nd->pin_count++], toks[i]);
        return;
    }

    if (strcmp(toks[0], "NET") == 0 && n >= 3) {
        if (net_count >= MAX_NETS) { fprintf(stderr, "too many nets\n"); exit(1); }
        net_t *nt = &nets[net_count++];
        strcpy(nt->id, toks[1]);
        nt->term_count = 0;
        for (int i = 2; i < n && nt->term_count < MAX_PINS * 4; i++)
            strcpy(nt->terms[nt->term_count++], toks[i]);
        return;
    }
    /* PACKET lines are ignored here (handled by sim.c). */
}

/* Resolve a "NODE.pin" terminal to its owning node id (before the dot). */
static void term_node(const char *term, char *out, size_t sz) {
    const char *dot = strchr(term, '.');
    if (!dot) { strncpy(out, term, sz - 1); out[sz - 1] = 0; return; }
    size_t len = (size_t)(dot - term);
    if (len >= sz) len = sz - 1;
    strncpy(out, term, len);
    out[len] = 0;
}

static void dump_graph(void) {
    printf("=== Nodes ===\n");
    for (int i = 0; i < node_count; i++) {
        printf("  %-6s type=%-12s pins:", nodes[i].id, nodes[i].type);
        for (int p = 0; p < nodes[i].pin_count; p++)
            printf(" %s", nodes[i].pins[p]);
        printf("\n");
    }
    printf("\n=== Nets (connection graph) ===\n");
    for (int i = 0; i < net_count; i++) {
        printf("  %-6s connects:", nets[i].id);
        for (int t = 0; t < nets[i].term_count; t++) {
            char owner[32];
            term_node(nets[i].terms[t], owner, sizeof(owner));
            printf(" %s", owner);
            if (find_node(owner) == NULL)
                printf("[UNKNOWN]");
        }
        printf("\n");
    }
}

static void dump_adjacency(void) {
    printf("\n=== Adjacency (node -> direct neighbours) ===\n");
    for (int i = 0; i < node_count; i++) {
        printf("  %-6s:", nodes[i].id);
        for (int j = 0; j < net_count; j++) {
            int here = 0;
            for (int t = 0; t < nets[j].term_count; t++) {
                char owner[32];
                term_node(nets[j].terms[t], owner, sizeof(owner));
                if (strcmp(owner, nodes[i].id) == 0) { here = 1; break; }
            }
            if (!here) continue;
            for (int t = 0; t < nets[j].term_count; t++) {
                char owner[32];
                term_node(nets[j].terms[t], owner, sizeof(owner));
                if (strcmp(owner, nodes[i].id) != 0)
                    printf(" %s(%s)", owner, nets[j].id);
            }
        }
        printf("\n");
    }
}

int main(int argc, char **argv) {
    const char *path = (argc > 1) ? argv[1] : "sample.net";
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); return 1; }
    char line[512];
    while (fgets(line, sizeof(line), f))
        parse_line(line);
    fclose(f);
    dump_graph();
    dump_adjacency();
    return 0;
}
