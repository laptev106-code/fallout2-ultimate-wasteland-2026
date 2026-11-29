// Lightweight 2D Highlight Bloom (no depth buffer required) for Fallout 2 ReShade 6.x DX9
#include "ReShadeUI.fxh"
#include "ReShade.fxh"

uniform float BloomThreshold < __UNIFORM_SLIDER_FLOAT1
	ui_min = 0.35; ui_max = 0.95;
	ui_label = "Bloom Threshold";
> = 0.68;

uniform float BloomIntensity < __UNIFORM_SLIDER_FLOAT1
	ui_min = 0.00; ui_max = 0.60;
	ui_label = "Bloom Intensity";
> = 0.14;

uniform float BloomSpread < __UNIFORM_SLIDER_FLOAT1
	ui_min = 1.0; ui_max = 6.0;
	ui_label = "Bloom Radius";
> = 2.5;

texture texSoftBloomA { Width = BUFFER_WIDTH / 2; Height = BUFFER_HEIGHT / 2; Format = RGBA8; };
sampler samplerBloomA { Texture = texSoftBloomA; };

void PS_BloomExtract(float4 vpos : SV_Position, float2 texcoord : TEXCOORD, out float4 res : SV_Target0)
{
	float2 d = ReShade::PixelSize * 1.5;
	float3 c = tex2D(ReShade::BackBuffer, texcoord).rgb * 0.4;
	c += tex2D(ReShade::BackBuffer, texcoord + float2(-d.x, -d.y)).rgb * 0.15;
	c += tex2D(ReShade::BackBuffer, texcoord + float2( d.x, -d.y)).rgb * 0.15;
	c += tex2D(ReShade::BackBuffer, texcoord + float2(-d.x,  d.y)).rgb * 0.15;
	c += tex2D(ReShade::BackBuffer, texcoord + float2( d.x,  d.y)).rgb * 0.15;

	float luma = max(c.r, max(c.g, c.b));
	float mask = smoothstep(BloomThreshold, min(0.99, BloomThreshold + 0.25), luma);
	res = float4(c * mask, 1.0);
}

void PS_BloomComposite(float4 vpos : SV_Position, float2 texcoord : TEXCOORD, out float4 res : SV_Target0)
{
	float2 stepUv = ReShade::PixelSize * BloomSpread * 2.0;
	float3 glow = tex2D(samplerBloomA, texcoord).rgb * 0.28;
	glow += tex2D(samplerBloomA, texcoord + float2(-stepUv.x, 0.0)).rgb * 0.11;
	glow += tex2D(samplerBloomA, texcoord + float2( stepUv.x, 0.0)).rgb * 0.11;
	glow += tex2D(samplerBloomA, texcoord + float2(0.0, -stepUv.y)).rgb * 0.11;
	glow += tex2D(samplerBloomA, texcoord + float2(0.0,  stepUv.y)).rgb * 0.11;
	glow += tex2D(samplerBloomA, texcoord + float2(-stepUv.x, -stepUv.y)).rgb * 0.07;
	glow += tex2D(samplerBloomA, texcoord + float2( stepUv.x, -stepUv.y)).rgb * 0.07;
	glow += tex2D(samplerBloomA, texcoord + float2(-stepUv.x,  stepUv.y)).rgb * 0.07;
	glow += tex2D(samplerBloomA, texcoord + float2( stepUv.x,  stepUv.y)).rgb * 0.07;

	float3 base = tex2D(ReShade::BackBuffer, texcoord).rgb;
	// Screen-like soft additive blend so bright HUD/pip-boy lights do not clip harshly
	float3 outRgb = base + glow * BloomIntensity * (1.0 - base * 0.45);
	res = float4(saturate(outRgb), 1.0);
}

technique SoftBloom
{
	pass Extract
	{
		VertexShader = PostProcessVS;
		PixelShader = PS_BloomExtract;
		RenderTarget = texSoftBloomA;
	}
	pass Composite
	{
		VertexShader = PostProcessVS;
		PixelShader = PS_BloomComposite;
	}
}
