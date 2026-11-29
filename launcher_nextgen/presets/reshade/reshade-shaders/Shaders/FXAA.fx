// Lightweight 2D Edge Antialiasing (FXAA 3.11 Luma-based) for Fallout 2 ReShade 6.x DX9
#include "ReShadeUI.fxh"
#include "ReShade.fxh"

uniform float Subpix < __UNIFORM_SLIDER_FLOAT1
	ui_min = 0.0; ui_max = 1.0;
	ui_label = "Subpixel Smoothing";
> = 0.45;

uniform float EdgeThreshold < __UNIFORM_SLIDER_FLOAT1
	ui_min = 0.05; ui_max = 0.35;
	ui_label = "Edge Threshold";
> = 0.166;

uniform float EdgeThresholdMin < __UNIFORM_SLIDER_FLOAT1
	ui_min = 0.02; ui_max = 0.12;
	ui_label = "Min Luma Threshold";
> = 0.06;

float FxaaLuma(float3 rgb)
{
	return dot(rgb, float3(0.299, 0.587, 0.114));
}

void PS_FXAA(float4 vpos : SV_Position, float2 texcoord : TEXCOORD, out float4 res : SV_Target0)
{
	float2 rcp = ReShade::PixelSize;
	float3 rgbM  = tex2D(ReShade::BackBuffer, texcoord).rgb;
	float3 rgbN  = tex2D(ReShade::BackBuffer, texcoord + float2(0.0, -rcp.y)).rgb;
	float3 rgbS  = tex2D(ReShade::BackBuffer, texcoord + float2(0.0,  rcp.y)).rgb;
	float3 rgbW  = tex2D(ReShade::BackBuffer, texcoord + float2(-rcp.x, 0.0)).rgb;
	float3 rgbE  = tex2D(ReShade::BackBuffer, texcoord + float2( rcp.x, 0.0)).rgb;

	float lumaM = FxaaLuma(rgbM);
	float lumaN = FxaaLuma(rgbN);
	float lumaS = FxaaLuma(rgbS);
	float lumaW = FxaaLuma(rgbW);
	float lumaE = FxaaLuma(rgbE);

	float rangeMin = min(lumaM, min(min(lumaN, lumaS), min(lumaW, lumaE)));
	float rangeMax = max(lumaM, max(max(lumaN, lumaS), max(lumaW, lumaE)));
	float range = rangeMax - rangeMin;

	if (range < max(EdgeThresholdMin, rangeMax * EdgeThreshold))
	{
		res = float4(rgbM, 1.0);
		return;
	}

	float3 rgbNW = tex2D(ReShade::BackBuffer, texcoord + float2(-rcp.x, -rcp.y)).rgb;
	float3 rgbNE = tex2D(ReShade::BackBuffer, texcoord + float2( rcp.x, -rcp.y)).rgb;
	float3 rgbSW = tex2D(ReShade::BackBuffer, texcoord + float2(-rcp.x,  rcp.y)).rgb;
	float3 rgbSE = tex2D(ReShade::BackBuffer, texcoord + float2( rcp.x,  rcp.y)).rgb;

	float lumaNW = FxaaLuma(rgbNW);
	float lumaNE = FxaaLuma(rgbNE);
	float lumaSW = FxaaLuma(rgbSW);
	float lumaSE = FxaaLuma(rgbSE);

	float lumaNS = lumaN + lumaS;
	float lumaWE = lumaW + lumaE;
	float subpixRcpRange = 1.0 / range;
	float subpixNSWE = lumaNS + lumaWE;
	float edgeHorz1 = (-2.0 * lumaM) + lumaNS;
	float edgeVert1 = (-2.0 * lumaM) + lumaWE;

	float lumaNESE = lumaNE + lumaSE;
	float lumaNWNE = lumaNW + lumaNE;
	float edgeHorz2 = (-2.0 * lumaE) + lumaNESE;
	float edgeVert2 = (-2.0 * lumaN) + lumaNWNE;

	float lumaNWSW = lumaNW + lumaSW;
	float lumaSWSE = lumaSW + lumaSE;
	float edgeHorz4 = (abs(edgeHorz1) * 2.0) + abs(edgeHorz2);
	float edgeVert4 = (abs(edgeVert1) * 2.0) + abs(edgeVert2);
	float edgeHorz3 = (-2.0 * lumaW) + lumaNWSW;
	float edgeVert3 = (-2.0 * lumaS) + lumaSWSE;
	float edgeHorz = abs(edgeHorz3) + edgeHorz4;
	float edgeVert = abs(edgeVert3) + edgeVert4;

	bool horzSpan = edgeHorz >= edgeVert;
	float luma1 = horzSpan ? lumaN : lumaW;
	float luma2 = horzSpan ? lumaS : lumaE;
	float gradient1 = luma1 - lumaM;
	float gradient2 = luma2 - lumaM;

	float lengthSign = horzSpan ? rcp.y : rcp.x;
	if (abs(gradient1) >= abs(gradient2))
		lengthSign = -lengthSign;

	float subpixA = subpixNSWE * 2.0 + (lumaNWSW + lumaNESE);
	float subpixB = clamp((subpixA * (1.0 / 12.0)) - lumaM, -1.0, 1.0);
	float subpixC = saturate(abs(subpixB) * subpixRcpRange);
	float subpixD = ((-2.0 * subpixC) + 3.0) * (subpixC * subpixC);
	float blend = (subpixD * subpixD) * Subpix;

	float2 posB = texcoord;
	if (horzSpan)
		posB.y += lengthSign * 0.5 * blend;
	else
		posB.x += lengthSign * 0.5 * blend;

	float3 outRgb = lerp(rgbM, tex2D(ReShade::BackBuffer, posB).rgb, saturate(blend + 0.35));
	res = float4(outRgb, 1.0);
}

technique FXAA
{
	pass FXAA_Apply
	{
		VertexShader = PostProcessVS;
		PixelShader = PS_FXAA;
	}
}
