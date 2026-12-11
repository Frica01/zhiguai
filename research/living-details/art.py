
def patch(s,replace):
 s=replace(s,"artist(plan.hx,plan.hz,plan.side*Math.PI/2,.90,'horse');","artist(plan.hx,plan.hz,Math.atan2(2.1,path(plan.hz-2.1)-plan.hx),.90,'horse');")
 s=replace(s,"figure(xx,z0,side*.24,.85+rr()*.14);","figure(xx,z0,Math.atan2(xx-path(z0-1.7),1.7),.85+rr()*.14);")
 s=replace(s,"artist(plan.gx,plan.gz,plan.side*.24,.91,'girl');","artist(plan.gx,plan.gz,Math.atan2(plan.gx-path(plan.gz-1.7),1.7),.91,'girl');")
 s=replace(s,"face:mat(prefix+'paper face','#c1b7a0')","face:mat(prefix+'paper face','#c8c5b5')")
 s=replace(s,"rouge:mat(prefix+'rouge','#98564f')","rouge:mat(prefix+'rouge','#8c3d38')")
 s=replace(s,"[s*.092-.041,1.248,-.100],[s*.092+.041,1.248,-.100],[s*.092+.021,1.218,-.100],[s*.092-.022,1.218,-.100]","[s*.092-.041,1.257,-.100],[s*.092+.041,1.257,-.100],[s*.092+.019,1.202,-.100],[s*.092-.019,1.202,-.100]")
 s=replace(s,"[[-.045,1.10,-.100],[.045,1.10,-.100],[0,1.075,-.100]]","[[-.052,1.105,-.100],[.052,1.105,-.100],[0,1.092,-.100]]")
 return s
