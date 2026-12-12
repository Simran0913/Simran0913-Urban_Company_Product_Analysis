// Same-origin hosting; preserve the optional legacy two-server local workflow.
window.DISCOVERY_API = (['localhost', '127.0.0.1'].includes(location.hostname) && location.port === '5500')
  ? `${location.protocol}//${location.hostname}:8000` : location.origin;
