export function seekWithCssMotion(timeSec) {
  const clock = (window.__cssMotionClock ??= { startedAt: new WeakMap(), lastSec: null });
  const jumped = clock.lastSec === null || timeSec < clock.lastSec;
  const isTransition = (animation) => animation instanceof CSSTransition;

  for (const animation of document.getAnimations()) {
    if (clock.startedAt.has(animation)) animation.currentTime = (timeSec - clock.startedAt.get(animation)) * 1000;
  }
  const seekFn = window.seek ?? window.__seekToTime;
  const seekResult = seekFn(timeSec);
  if (seekResult && typeof seekResult.then === 'function') {
    throw new Error('seek returned a Promise; use seekPageToTime in seek-capture instead');
  }
  for (const animation of document.getAnimations()) {
    if (jumped && isTransition(animation)) {
      animation.finish();
    } else if (!clock.startedAt.has(animation)) {
      const startedAt = clock.lastSec === null ? 0 : timeSec;
      clock.startedAt.set(animation, startedAt);
      animation.pause();
      animation.currentTime = (timeSec - startedAt) * 1000;
    }
  }
  clock.lastSec = timeSec;
}

export const seekPageToTimeSource = `async function seekPageToTime(timeSec, cutTimesS) {
  const cuts = Array.isArray(cutTimesS) ? cutTimesS : [];
  const clock = (window.__cssMotionClock ??= { startedAt: new WeakMap(), lastSec: null });
  const prev = clock.lastSec;
  const crossedCut = prev !== null && cuts.some((c) => prev < c && c <= timeSec);
  const jumped = clock.lastSec === null || timeSec < clock.lastSec || crossedCut;
  if (crossedCut) {
    clock.startedAt = new WeakMap();
    clock.lastSec = null;
  }
  const isTransition = (animation) => animation instanceof CSSTransition;
  for (const animation of document.getAnimations()) {
    if (clock.startedAt.has(animation)) animation.currentTime = (timeSec - clock.startedAt.get(animation)) * 1000;
  }
  const seekFn = window.seek ?? window.__seekToTime;
  await Promise.resolve(seekFn(timeSec));
  for (const animation of document.getAnimations()) {
    if (jumped && isTransition(animation)) {
      animation.finish();
    } else if (!clock.startedAt.has(animation)) {
      const startedAt = clock.lastSec === null ? 0 : timeSec;
      clock.startedAt.set(animation, startedAt);
      animation.pause();
      animation.currentTime = (timeSec - startedAt) * 1000;
    }
  }
  clock.lastSec = timeSec;
}`;