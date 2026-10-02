// Prepare the small portrait frames once. Per-frame drawing uses only cached
// images: no canvas filters, pixel conversion, or new artwork during playback.
export function preparePortraitFrames(data, atlases) {
  const cache = new Map();
  return data.portraits.map((frames) => frames.map((index, step) => {
    const saturation = frames.length > 1 ? step / (frames.length - 1) : 1;
    const key = `${index}:${saturation}`;
    if (cache.has(key)) return cache.get(key);
    const [sheet, x, y, width, height, dx, dy] = data.sprites[index];
    const image = document.createElement("canvas");
    image.width = width;
    image.height = height;
    const context = image.getContext("2d");
    context.drawImage(atlases[sheet], x, y, width, height, 0, 0, width, height);
    if (saturation < 1) {
      const pixels = context.getImageData(0, 0, width, height);
      const rgba = pixels.data;
      for (let i = 0; i < rgba.length; i += 4) {
        const gray = 0.2126 * rgba[i] + 0.7152 * rgba[i + 1] + 0.0722 * rgba[i + 2];
        for (let channel = 0; channel < 3; channel++)
          rgba[i + channel] = gray + saturation * (rgba[i + channel] - gray);
      }
      context.putImageData(pixels, 0, 0);
    }
    const frame = { image, dx, dy, width: width / data.assetScale, height: height / data.assetScale };
    cache.set(key, frame);
    return frame;
  }));
}
