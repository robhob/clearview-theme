<?php

namespace Modules\ClearviewTheme\Providers;

use Illuminate\Support\ServiceProvider;

if (!defined('CLEARVIEWTHEME_MODULE')) {
    define('CLEARVIEWTHEME_MODULE', 'clearviewtheme');
}

class ClearviewThemeServiceProvider extends ServiceProvider
{
    /**
     * Name of the cookie that remembers the kill switch in this browser.
     */
    const OFF_COOKIE = 'clearviewtheme_off';

    /**
     * Runs in <head>: adds html.ct-dark for "dark", or for "auto" when the
     * device is in dark mode. The cookie is set by the menu in theme.js.
     */
    const MODE_SCRIPT = "(function(){try{var d=document.documentElement,"
        ."m=(document.cookie.match(/(?:^|;\\s*)clearviewtheme_mode=(light|dark|auto)/)||[])[1]||'light';"
        ."d.setAttribute('data-ct-mode',m);"
        ."if(m==='dark'||(m==='auto'&&window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)){d.classList.add('ct-dark');}"
        ."}catch(e){}})();";

    /**
     * Result of the kill-switch check, worked out once per request.
     */
    protected $disabled = null;

    public function boot()
    {
        $this->hooks();
    }

    public function register()
    {
        //
    }

    protected function hooks()
    {
        // Stylesheets: fonts, icons, then the theme itself.
        \Eventy::addFilter('stylesheets', function ($styles) {
            if ($this->themeDisabled()) {
                return $styles;
            }
            $path = \Module::getPublicPath(CLEARVIEWTHEME_MODULE);
            $styles[] = $path.'/css/fonts.css';
            $styles[] = $path.'/css/icons.css';
            $styles[] = $path.'/css/dark-base.css';
            $styles[] = $path.'/css/theme.css';
            $styles[] = $path.'/css/dark.css';

            return $styles;
        });

        // Dark mode: decide before the page is drawn, so there's no white flash.
        // Reads the Light / Dark / Match device choice saved by theme.js.
        \Eventy::addAction('layout.head', function () {
            if ($this->themeDisabled()) {
                return;
            }
            $nonce = method_exists('\Helper', 'cspNonceAttr') ? \Helper::cspNonceAttr() : '';
            echo '<script'.$nonce.'>'.self::MODE_SCRIPT.'</script>';
        });

        // Script for the layout changes CSS can't make on its own.
        \Eventy::addFilter('javascripts', function ($javascripts) {
            if ($this->themeDisabled()) {
                return $javascripts;
            }
            $javascripts[] = \Module::getPublicPath(CLEARVIEWTHEME_MODULE).'/js/theme.js';

            return $javascripts;
        });

        // Marker class: every rule and script in the theme only acts when this is present.
        \Eventy::addAction('body.class', function () {
            if (!$this->themeDisabled()) {
                echo ' ct-theme';
            }
        });

        // Settings the script needs (company name shown next to the logo).
        \Eventy::addAction('javascript', function () {
            if ($this->themeDisabled()) {
                return;
            }
            try {
                $name = \App\Option::getCompanyName();
            } catch (\Throwable $e) {
                $name = '';
            }
            echo 'window.ctThemeConfig = '.json_encode(['brand' => (string) $name], JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT).';';
        });
    }

    /**
     * Kill switch.
     *
     *   ?notheme=1  turns the theme off in this browser (remembered for 30 days)
     *   ?notheme=0  turns it back on
     *
     * Only the browser that used the switch is affected; everyone else keeps the theme.
     * Any failure here falls back to "theme off", so the switch can never be what breaks a page.
     */
    protected function themeDisabled()
    {
        if ($this->disabled !== null) {
            return $this->disabled;
        }

        try {
            $request = request();
            $flag = $request->query('notheme');

            if ($flag === '1') {
                \Cookie::queue(self::OFF_COOKIE, '1', 60 * 24 * 30);
                $this->disabled = true;
            } elseif ($flag === '0') {
                \Cookie::queue(\Cookie::forget(self::OFF_COOKIE));
                $this->disabled = false;
            } else {
                $this->disabled = ($request->cookie(self::OFF_COOKIE) === '1');
            }
        } catch (\Throwable $e) {
            $this->disabled = true;
        }

        return $this->disabled;
    }
}
