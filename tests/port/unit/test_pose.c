#include <stdio.h>
#include "port/game/player_pose.h"

#define CHECK(expr) do { if (!(expr)) { fprintf(stderr, "line %d: %s\n", __LINE__, #expr); return 1; } } while (0)

int main(void)
{
   BITMAP bitmap = {0};
   BITMAP *frames[15];
   Tplayer p = {0};
   volatile int timer;
   PlayerPose pose;
   const int idle[][2] = {{-1,9}, {0,9}, {11,9}, {12,0}, {24,0}, {25,10}, {36,10}, {37,0}};
   bitmap.w = 31;
   bitmap.h = 42;
   for (int i = 0; i < 15; ++i) frames[i] = &bitmap;
   for (size_t i = 0; i < sizeof(idle) / sizeof(*idle); ++i) {
      timer = idle[i][0];
      p.frame = 2;
      pose = player_pose(&p, frames, 0, &timer);
      CHECK(pose.image == idle[i][1] && p.frame == 0);
      CHECK(pose.flip && pose.ox == -15 && pose.oy == -41);
   }
   timer = 25;
   p.y = 400;
   CHECK(player_pose(&p, frames, 201, &timer).image == 10);
   p.y = 401;
   CHECK(player_pose(&p, frames, 200, &timer).image == 10);
   CHECK(player_pose(&p, frames, 201, &timer).image == 11);
   p.edge = 2;
   pose = player_pose(&p, frames, 201, &timer);
   CHECK(pose.image == 13 && pose.flip && pose.ox == -20);
   timer = 0;
   p.edge = 1;
   pose = player_pose(&p, frames, 0, &timer);
   CHECK(pose.image == 14 && !pose.flip && pose.ox == -11);
   p.edge = 0;
   p.sx = 0.02;
   p.frame = 2;
   CHECK(player_pose(&p, frames, 0, &timer).image == 1 && p.frame == 0);
   p.sx = -0.2;
   p.frame = 3;
   CHECK(player_pose(&p, frames, 0, &timer).image == 4);
   p.frame = 4;
   CHECK(player_pose(&p, frames, 0, &timer).image == 1 && p.frame == 0);
   p.status = 1;
   p.sy = -4;
   CHECK(player_pose(&p, frames, 0, &timer).image == 5);
   p.status = 3;
   p.sy = 4;
   CHECK(player_pose(&p, frames, 0, &timer).image == 7);
   p.sx = 0;
   CHECK(player_pose(&p, frames, 0, &timer).image == 8);
   p.rotate = 1;
   pose = player_pose(&p, frames, 0, &timer);
   CHECK(pose.image == 12 && pose.rotating && !pose.flip && pose.oy == -50);
   puts("Player pose tests passed");
   return 0;
}
