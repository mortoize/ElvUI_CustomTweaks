local E, L, V, P, G = unpack(ElvUI)
local CT = E:GetModule("CustomTweaks")
if not E.private["CustomTweaks"] or not E.private["CustomTweaks"]["NoBorders"] then return end;

--Cache global variables
local unpack, getmetatable = unpack, getmetatable
local hooksecurefunc = hooksecurefunc
local RAID_CLASS_COLORS = RAID_CLASS_COLORS


-- Preserve the native eight-argument template implementation, background,
-- callbacks and registries; change only its resulting edge policy.
local function noEdge(frame)
 if not frame.GetBackdrop then return end
 local old=frame:GetBackdrop();if not old then return end
 local backdrop={};for key,value in pairs(old)do backdrop[key]=value end
 backdrop.edgeFile=nil;backdrop.edgeSize=0;backdrop.insets={left=0,right=0,top=0,bottom=0}
 local r,g,b,a=frame:GetBackdropColor()
 frame:SetBackdrop(backdrop);frame:SetBackdropColor(r,g,b,a);frame:SetBackdropBorderColor(0,0,0,0)
 for _,key in ipairs({'iborder','oborder'})do local edge=frame[key];if edge then edge:Hide()end end
end
local handled=setmetatable({},{__mode='k'})
local function add(object)
 local mt=getmetatable(object);mt=mt and mt.__index
 if type(mt)=='table'and type(mt.SetTemplate)=='function'and not handled[mt]then
  handled[mt]=true;hooksecurefunc(mt,'SetTemplate',noEdge)
 end
end
local frame=CreateFrame('Frame');add(frame);add(frame:CreateTexture());add(frame:CreateFontString())
local object=EnumerateFrames();while object do add(object);object=EnumerateFrames(object)end
