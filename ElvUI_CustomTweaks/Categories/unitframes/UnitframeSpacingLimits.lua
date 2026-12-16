local E, L, V, P, G = unpack(ElvUI)
if not E.private["unitframe"].enable or not E.private["CustomTweaks"] or not E.private["CustomTweaks"]["UnitFrameSpacingLimits"] then return end;

local CT = E:GetModule("CustomTweaks")

local function ConfigTable()
 local args=E.Options.args.unitframe.args
 for _,name in ipairs({'party','raid','raid40'})do
  local group=args[name];local positions=group and group.args.generalGroup and group.args.generalGroup.args.positionsGroup
  if positions then for _,key in ipairs({'verticalSpacing','horizontalSpacing'})do if positions.args[key]then positions.args[key].max=200 end end end
 end
end

CT.Configs["UnitFrameSpacingLimits"] = ConfigTable