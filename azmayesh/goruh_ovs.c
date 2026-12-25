#define _GNU_SOURCE
#include <dlfcn.h>
#include <openssl/ssl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

SSL *SSL_new(SSL_CTX *zamine)
{
    static SSL *(*asli)(SSL_CTX *);
    char goruhha[256] = "";
    const char *masir = getenv("DRSYNTH_GORUHHA");
    FILE *parvande = masir ? fopen(masir, "r") : NULL;
    SSL *jalase;

    if (!asli)
        asli = (SSL *(*)(SSL_CTX *))dlsym(RTLD_NEXT, "SSL_new");
    if (parvande) {
        if (!fgets(goruhha, sizeof goruhha, parvande))
            goruhha[0] = 0;
        fclose(parvande);
    }
    goruhha[strcspn(goruhha, "\n")] = 0;
    jalase = asli(zamine);
    if (jalase && (!goruhha[0] || !SSL_set1_groups_list(jalase, goruhha) || !SSL_set_min_proto_version(jalase, TLS1_3_VERSION))) {
        SSL_free(jalase);
        return NULL;
    }
    return jalase;
}
