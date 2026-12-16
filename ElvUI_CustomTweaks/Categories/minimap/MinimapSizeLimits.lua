local E, L, V, P, G = unpack(ElvUI)
if not E.private["general"]["minimap"].enable or not E.private["CustomTweaks"] or not E.private["CustomTweaks"]["MinimapSizeLimits"] then return end;

local CT = E:GetModule("CustomTweaks")

local function ConfigTable()
 local maps=E.Options.args.maps;local mini=maps and maps.args.minimap
 local size=mini and mini.args.size
 if size then size.min=math.min(size.min or 40,40)end
end

CT.Configs["MinimapSizeLimits"] = ConfigTable