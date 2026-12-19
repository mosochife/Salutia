const colors = require('tailwindcss/colors')

module.exports = {
  content: ["./app/templates/**/*.html"],
  corePlugins: { preflight: false },
  theme: {
    extend: {
      colors: {
        primary: colors.indigo,
        info: colors.sky,
        success: colors.emerald,
      },
    },
  },
}
