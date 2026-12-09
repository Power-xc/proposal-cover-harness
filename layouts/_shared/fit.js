// 제목·콘셉트가 글 영역(data-max px)을 넘으면 글자 크기를 줄인다. 결과는 body[data-fit] 에 남긴다.
function shrinkToFit(el, max, floorRatio) {
  var size = parseFloat(getComputedStyle(el).fontSize);
  var floor = size * floorRatio;
  var widest = function () {
    var kids = el.querySelectorAll(".line");
    var boxes = kids.length ? Array.prototype.map.call(kids, function (k) { return k.getBoundingClientRect().width; })
                            : [el.getBoundingClientRect().width];
    return Math.max.apply(null, boxes);
  };
  while (widest() > max && size > floor) { size -= 1; el.style.fontSize = size + "px"; }
  return { size: size, ok: widest() <= max };
}

function fitText() {
  var title = document.querySelector(".title");
  var concept = document.querySelector(".concept");
  if (!title) { document.body.dataset.fit = "ok"; return; }
  var max = +document.querySelector(".text").dataset.max;
  var t = shrinkToFit(title, max, 0.7);
  var c = shrinkToFit(concept, max, 0.75);
  document.body.dataset.fit = (t.ok && c.ok) ? "ok" : "overflow";
  document.body.dataset.titlePx = t.size;
  document.body.dataset.conceptPx = c.size;
}

document.fonts.ready.then(function () { fitText(); });
