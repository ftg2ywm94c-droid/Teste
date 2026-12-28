import path from 'path'; import webpack from 'webpack';
export const override = (c) => { const v = process.env.VIDEO, full = process.env.REMOTION_LOOK === 'full';
  const def = [new webpack.DefinePlugin({"process.env.VIDEO": JSON.stringify(v), "process.env.SEM_LEGENDA": JSON.stringify(process.env.SEM_LEGENDA ?? "")})];
  const plugins = full ? [...(c.plugins ?? []), new webpack.NormalModuleReplacementPlugin(/(^|\/)chars\/(rig|charparts|faceLight)$/, (r) => { r.request = r.request.replace(/chars\/(rig|charparts|faceLight)$/, 'chars_full/$1'); }), ...def] : [...(c.plugins ?? []), ...def];
  return {...c, plugins, resolve: {...c.resolve, alias: {...(c.resolve?.alias ?? {}), '@story': path.resolve('src/videos', v)}}}; };
