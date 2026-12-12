#ifndef ITOWER_PLAYER_POSE_H
#define ITOWER_PLAYER_POSE_H

#include <math.h>
#include "recovered/Tplayer.h"

typedef struct {
   int image, flip, rotating;
   int ox, oy;
} PlayerPose;

/* Choose once per drawn frame. The walk counter is advanced by update_frame,
 * but the historical game resets it here, even when a rotation hides it. */
static inline PlayerPose player_pose(Tplayer *p, BITMAP *const *frames, int offset,
                                     const volatile int *timer)
{
   PlayerPose pose = {0};
   int image = 6;
   double speed = fabs(p->sx);
   if (!p->status)
      image = speed < 0.02 ? 0 : 1;
   else if (p->status == 1 && p->sy < -3.0)
      image = 5;
   else if ((p->status == 2 || p->status == 3) && p->sy > 3.0)
      image = 7;
   if (image >= 5 && speed < 0.01)
      image = 8;

   if (image != 1 || speed < 0.2 || p->frame > 3)
      p->frame = 0;

   pose.oy = 1 - frames[0]->h;
   if (!image && p->edge) {
      pose.image = (*timer & 8) ? 13 : 14;
      pose.flip = p->edge == 2;
      pose.ox = pose.flip ? 11 - frames[pose.image]->w : -11;
      return pose;
   }
   if (!image) {
      /* Each reached threshold reads the volatile timer independently. */
      if (offset > 200 && p->y > 400.0)
         image = 11;
      else if (*timer <= 11)
         image = 9;
      else if (*timer > 24 && *timer <= 36)
         image = 10;
   } else if (p->rotate) {
      image = 12;
      pose.rotating = 1;
      pose.oy = -8 - frames[0]->h;
   } else {
      image += p->frame;
   }
   pose.image = image;
   pose.flip = !pose.rotating && !(p->sx > 0.0);
   pose.ox = -(frames[image]->w / 2);
   return pose;
}

void port_snapshot_pre(void);
void port_snapshot_post(PlayerPose pose);

#endif
