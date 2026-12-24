import { useState } from "react";
import type { Finding } from "./api";

type Props = { url: string; findings: Finding[] };

export default function PhotoWithBoxes({ url, findings }: Props) {
  const [size, setSize] = useState<{ width: number; height: number }>();
  const [failed, setFailed] = useState(false);

  if (failed)
    return <p className="error" role="alert">The photo could not be loaded. Reload the page.</p>;

  // Findings are in pixels of the photo after EXIF rotation, and so is naturalWidth/Height.
  const percent = (value: number, total: number) => `${(value / total) * 100}%`;
  return (
    <div className="photo">
      <img
        src={url}
        alt="Your teeth with marked regions"
        onLoad={({ currentTarget: image }) =>
          setSize({ width: image.naturalWidth, height: image.naturalHeight })
        }
        onError={() => setFailed(true)}
      />
      {size &&
        findings.map((finding, index) => (
          <div
            key={index}
            className="box"
            style={{
              left: percent(finding.x, size.width),
              top: percent(finding.y, size.height),
              width: percent(finding.width, size.width),
              height: percent(finding.height, size.height),
            }}
          >
            <span>{index + 1}</span>
          </div>
        ))}
    </div>
  );
}
