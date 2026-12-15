#ifndef NOCCHIO_COMIC_H
#define NOCCHIO_COMIC_H

#include <glib.h>

typedef struct _NocchioComic NocchioComic;

NocchioComic *nocchio_comic_open(const char *path, GError **error);

void nocchio_comic_free(NocchioComic *comic);

guint nocchio_comic_get_n_pages(const NocchioComic *comic);

const char *nocchio_comic_get_page_name(const NocchioComic *comic,
                                          guint index);

#endif
