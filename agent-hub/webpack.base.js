const path = require('path');

/** @type {(env: Record<string, unknown>, argv: { mode?: string }) => import('webpack').Configuration} */
module.exports = (_env, argv = {}) => {
  const isProd = argv.mode !== 'development';

  return {
    mode: isProd ? 'production' : 'development',
    target: 'node',
    entry: path.resolve(__dirname, 'src/index.ts'),
    devtool: isProd ? 'source-map' : 'inline-source-map',

    resolve: {
      extensions: ['.ts', '.tsx', '.js', '.jsx'],
      extensionAlias: {
        '.js': ['.ts', '.tsx', '.js'],
      },
    },

    externals: [
      // กัน bundle ซ้ำสำหรับ library/barrel package
      /^@repo\//,
    ],

    module: {
      rules: [
        {
          test: /\.[jt]sx?$/,
          exclude: /node_modules/,
          use: {
            loader: 'swc-loader',
            options: {
              jsc: {
                parser: {
                  syntax: 'typescript',
                  tsx: true,
                  decorators: false,
                },
                transform: {
                  react: {
                    runtime: 'automatic',
                  },
                },
                target: 'es2022',
                loose: false,
              },
              module: {
                type: 'commonjs',
              },
              sourceMaps: true,
            },
          },
        },
      ],
    },

    output: {
      path: path.resolve(__dirname, 'dist'),
      filename: 'index.js',
      clean: true,
      library: {
        type: 'commonjs2',
      },
      globalObject: 'this',
    },

    optimization: {
      minimize: isProd,
    },

    stats: 'errors-warnings',
  };
};
