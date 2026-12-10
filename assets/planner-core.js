const seasons = ['Spring', 'Summer', 'Fall', 'Winter'];
function dateMatches(setting, season, day, year) {
  if (!setting.isUsingSpecificDate) return true;
  const ordinal = (date) => seasons.indexOf(date.season) * 28 + date.day;
  const today = seasons.indexOf(season) * 28 + day;
  return setting.dateRangeList.some(range => {
    const start = ordinal(range.startsFrom), end = ordinal(range.lastsTill);
    if (range.random) return false;
    if (range.isValidIndefinitelyOnceStarted) return (year - 1) * 112 + today >= (range.startsFrom.year - 1) * 112 + start;
    if (range.isValidOnSpecificDate && year !== range.startsFrom.year) return false;
    return start <= end ? today >= start && today <= end : today >= start || today <= end;
  });
}
function fishPlan(data, selection) {
  return data.fish.filter(fish => fish.isEnabled).map(fish => {
    const routes = fish.spawnSettings.filter(s => s.spawnSeason[selection.season.toLowerCase()] && dateMatches(s, selection.season, selection.day, selection.year) && (selection.weather === 'any' || s.spawnWeather[selection.weather]) && (selection.time === 'any' || s.spawnTime[selection.time]));
    const p = fish.progress;
    const goals = [];
    if (!p.caught) goals.push('First catch');
    if (!p.donated) goals.push('Donate');
    if (p.offeringEligible && !p.offered) goals.push('Offer');
    if (!p.shipped) goals.push('Ship');
    return {...fish, routes, goals};
  }).filter(fish => fish.routes.length && (!selection.neededOnly || fish.goals.length)).sort((a,b) => b.goals.length - a.goals.length || a.name.localeCompare(b.name));
}
function cropPlan(data, selection) {
  const daysRemaining = 28 - selection.day;
  return data.crops.filter(c => c.seasons.includes(selection.season)).map(c => {
    const firstHarvest = selection.day + c.growth;
    const harvests = firstHarvest > 28 ? 0 : c.regrowth > 0 ? 1 + Math.floor((28 - firstHarvest) / c.regrowth) : Math.floor(daysRemaining / c.growth);
    const seedCost = c.seedPrice * (c.regrowth ? 1 : harvests);
    const revenue = harvests * c.sellPrice;
    const profit = harvests ? revenue - seedCost : 0;
    const available = c.rank <= selection.rank && (!c.shopSeasons.length || c.shopSeasons.includes(selection.season));
    return {...c, firstHarvest, harvests, seedCost: harvests ? seedCost : 0, revenue, profit, goldPerDay: daysRemaining ? profit / daysRemaining : 0, available};
  }).sort((a,b) => Number(b.available) - Number(a.available) || b.goldPerDay - a.goldPerDay || a.name.localeCompare(b.name));
}
if (typeof module !== 'undefined') module.exports = {dateMatches, fishPlan, cropPlan};
