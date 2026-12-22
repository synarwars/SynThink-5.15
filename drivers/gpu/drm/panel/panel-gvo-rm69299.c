// SPDX-License-Identifier: GPL-2.0-only
/*
 * GVO RM69299 1080x2248 command-mode panel used by Beryllium MP v2.1.
 *
 * Initialization sequence, reset timing and display mode are ported from
 * SynThinkV1-5.4:
 *   arch/arm64/boot/dts/xiaomi/common/display/
 *   dsi-panel-gvo-fhd-rm69299-cmd.dtsi
 *
 * Do not use this driver for the separate Tianma NT36672A or EBBG FT8719
 * panel variants.
 */

#include <linux/delay.h>
#include <linux/gpio/consumer.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/regulator/consumer.h>

#include <video/mipi_display.h>

#include <drm/drm_mipi_dsi.h>
#include <drm/drm_modes.h>
#include <drm/drm_panel.h>

struct gvo_rm69299 {
	struct drm_panel panel;
	struct mipi_dsi_device *dsi;
	struct regulator_bulk_data supplies[2];
	struct gpio_desc *reset_gpio;
	bool prepared;
};

static const char * const gvo_rm69299_supply_names[] = {
	"vddio",
	"vci",
};

static inline struct gvo_rm69299 *to_gvo_rm69299(struct drm_panel *panel)
{
	return container_of(panel, struct gvo_rm69299, panel);
}

static int gvo_rm69299_power_on(struct gvo_rm69299 *ctx)
{
	int ret;

	ret = regulator_bulk_enable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
	if (ret)
		return ret;

	/*
	 * Vendor reset sequence is physical high 1 ms, low 1 ms, high 10 ms.
	 * The board DTS declares GPIO_ACTIVE_LOW, so logical values are inverted.
	 */
	gpiod_set_value_cansleep(ctx->reset_gpio, 0);
	usleep_range(1000, 1500);
	gpiod_set_value_cansleep(ctx->reset_gpio, 1);
	usleep_range(1000, 1500);
	gpiod_set_value_cansleep(ctx->reset_gpio, 0);
	usleep_range(10000, 11000);

	return 0;
}

static void gvo_rm69299_power_off(struct gvo_rm69299 *ctx)
{
	/* Assert reset before removing the panel rails. */
	gpiod_set_value_cansleep(ctx->reset_gpio, 1);
	regulator_bulk_disable(ARRAY_SIZE(ctx->supplies), ctx->supplies);
}

static int gvo_rm69299_prepare(struct drm_panel *panel)
{
	struct gvo_rm69299 *ctx = to_gvo_rm69299(panel);
	struct mipi_dsi_device *dsi = ctx->dsi;
	int ret;

	if (ctx->prepared)
		return 0;

	ret = gvo_rm69299_power_on(ctx);
	if (ret)
		return ret;

	dsi->mode_flags |= MIPI_DSI_MODE_LPM;

	/* GVO RM69299 command sequence from the Beryllium MP vendor DTS. */
	ret = mipi_dsi_dcs_write_buffer(dsi, (u8[]) { 0xfe, 0x00 }, 2);
	if (ret < 0)
		goto power_off;

	/* The first vendor command has a 10 ms post-write delay. */
	msleep(10);

	/* Select vendor command page 0 before brightness and TE setup. */
	ret = mipi_dsi_dcs_write_buffer(dsi, (u8[]) { 0xfe, 0x00 }, 2);
	if (ret < 0)
		goto power_off;

	ret = mipi_dsi_dcs_write_buffer(dsi, (u8[]) { 0x51, 0x00, 0x00 }, 3);
	if (ret < 0)
		goto power_off;

	ret = mipi_dsi_dcs_write_buffer(dsi, (u8[]) { 0x35, 0x00 }, 2);
	if (ret < 0)
		goto power_off;

	ret = mipi_dsi_dcs_exit_sleep_mode(dsi);
	if (ret < 0)
		goto power_off;

	/* Vendor command table specifies 120 ms after exit-sleep. */
	msleep(120);

	ret = mipi_dsi_dcs_set_display_on(dsi);
	if (ret < 0)
		goto power_off;

	ctx->prepared = true;
	return 0;

power_off:
	gvo_rm69299_power_off(ctx);
	return ret;
}

static int gvo_rm69299_unprepare(struct drm_panel *panel)
{
	struct gvo_rm69299 *ctx = to_gvo_rm69299(panel);
	struct mipi_dsi_device *dsi = ctx->dsi;
	int ret;

	if (!ctx->prepared)
		return 0;

	dsi->mode_flags |= MIPI_DSI_MODE_LPM;

	ret = mipi_dsi_dcs_set_display_off(dsi);
	if (ret < 0)
		dev_err(panel->dev, "failed to turn display off: %d\n", ret);

	/* Vendor command table specifies 120 ms before enter-sleep. */
	msleep(120);

	ret = mipi_dsi_dcs_enter_sleep_mode(dsi);
	if (ret < 0)
		dev_err(panel->dev, "failed to enter sleep mode: %d\n", ret);

	msleep(120);
	gvo_rm69299_power_off(ctx);
	ctx->prepared = false;

	return 0;
}

static const struct drm_display_mode gvo_rm69299_mode = {
	.name = "1080x2248",
	.clock = 167598,
	.hdisplay = 1080,
	.hsync_start = 1080 + 56,
	.hsync_end = 1080 + 56 + 18,
	.htotal = 1080 + 56 + 18 + 56,
	.vdisplay = 2248,
	.vsync_start = 2248 + 26,
	.vsync_end = 2248 + 26 + 12,
	.vtotal = 2248 + 26 + 12 + 24,
	.type = DRM_MODE_TYPE_DRIVER | DRM_MODE_TYPE_PREFERRED,
};

static int gvo_rm69299_get_modes(struct drm_panel *panel,
				 struct drm_connector *connector)
{
	struct drm_display_mode *mode;

	mode = drm_mode_duplicate(connector->dev, &gvo_rm69299_mode);
	if (!mode)
		return -ENOMEM;

	connector->display_info.width_mm = 68;
	connector->display_info.height_mm = 137;
	drm_mode_set_name(mode);
	drm_mode_probed_add(connector, mode);

	return 1;
}

static const struct drm_panel_funcs gvo_rm69299_panel_funcs = {
	.prepare = gvo_rm69299_prepare,
	.unprepare = gvo_rm69299_unprepare,
	.get_modes = gvo_rm69299_get_modes,
};

static int gvo_rm69299_probe(struct mipi_dsi_device *dsi)
{
	struct device *dev = &dsi->dev;
	struct gvo_rm69299 *ctx;
	unsigned int i;
	int ret;

	ctx = devm_kzalloc(dev, sizeof(*ctx), GFP_KERNEL);
	if (!ctx)
		return -ENOMEM;

	ctx->dsi = dsi;
	for (i = 0; i < ARRAY_SIZE(ctx->supplies); i++) {
		ctx->supplies[i].supply = gvo_rm69299_supply_names[i];
	}

	ret = devm_regulator_bulk_get(dev, ARRAY_SIZE(ctx->supplies),
				      ctx->supplies);
	if (ret)
		return dev_err_probe(dev, ret, "failed to get panel supplies\n");

	/* VDDIO is the PM8998 L14 rail; VCI is the GPIO35 fixed regulator. */
	ret = regulator_set_load(ctx->supplies[0].consumer, 62000);
	if (ret)
		return dev_err_probe(dev, ret, "failed to set VDDIO load\n");

	ctx->reset_gpio = devm_gpiod_get(dev, "reset", GPIOD_OUT_HIGH);
	if (IS_ERR(ctx->reset_gpio))
		return dev_err_probe(dev, PTR_ERR(ctx->reset_gpio),
				     "failed to get reset GPIO\n");

	drm_panel_init(&ctx->panel, dev, &gvo_rm69299_panel_funcs,
		       DRM_MODE_CONNECTOR_DSI);
	ret = drm_panel_of_backlight(&ctx->panel);
	if (ret)
		return dev_err_probe(dev, ret, "failed to get backlight\n");

	drm_panel_add(&ctx->panel);
	mipi_dsi_set_drvdata(dsi, ctx);

	dsi->lanes = 4;
	dsi->format = MIPI_DSI_FMT_RGB888;
	/* The donor panel is explicitly dsi_cmd_mode, not video mode. */
	dsi->mode_flags = MIPI_DSI_MODE_LPM | MIPI_DSI_CLOCK_NON_CONTINUOUS;

	ret = mipi_dsi_attach(dsi);
	if (ret) {
		drm_panel_remove(&ctx->panel);
		return dev_err_probe(dev, ret, "failed to attach DSI device\n");
	}

	return 0;
}

static int gvo_rm69299_remove(struct mipi_dsi_device *dsi)
{
	struct gvo_rm69299 *ctx = mipi_dsi_get_drvdata(dsi);

	mipi_dsi_detach(dsi);
	drm_panel_remove(&ctx->panel);
	return 0;
}

static const struct of_device_id gvo_rm69299_of_match[] = {
	{ .compatible = "gvo,rm69299-1080p-cmd-display" },
	{ }
};
MODULE_DEVICE_TABLE(of, gvo_rm69299_of_match);

static struct mipi_dsi_driver gvo_rm69299_driver = {
	.probe = gvo_rm69299_probe,
	.remove = gvo_rm69299_remove,
	.driver = {
		.name = "panel-gvo-rm69299",
		.of_match_table = gvo_rm69299_of_match,
	},
};
module_mipi_dsi_driver(gvo_rm69299_driver);

MODULE_DESCRIPTION("GVO RM69299 1080x2248 DSI panel");
MODULE_LICENSE("GPL");
