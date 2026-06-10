export function NeonLogo() {
  return (
    <div className="logo-mark" aria-label="NeuroDrive">
      <span className="logo-emblem" aria-hidden="true">
        <svg viewBox="0 0 64 64" focusable="false">
          <path className="logo-orbit" d="M12 36c4-15 18-25 35-23 5 1 9 3 11 6" />
          <path className="logo-car" d="M15 38l6-12c1-3 4-5 8-5h12c4 0 7 2 9 5l5 12v7H15v-7Z" />
          <path className="logo-window" d="M27 27h13c3 0 5 1 6 4l2 5H22l3-6c0-2 1-3 2-3Z" />
          <path className="logo-circuit" d="M22 47h20m-10 0v7m10-7 8 7" />
          <circle className="logo-wheel" cx="25" cy="45" r="4" />
          <circle className="logo-wheel" cx="47" cy="45" r="4" />
          <circle className="logo-node" cx="32" cy="56" r="2.5" />
          <circle className="logo-node hot" cx="52" cy="55" r="2.5" />
          <circle className="logo-node" cx="56" cy="18" r="2.5" />
        </svg>
      </span>
      <span className="logo-wordmark">
        <span className="logo-name">NeuroDrive</span>
        <span className="logo-tag">AI rentals</span>
      </span>
    </div>
  );
}
