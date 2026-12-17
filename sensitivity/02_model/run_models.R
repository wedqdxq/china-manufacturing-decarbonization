# New sensitivity analyses. Writes only to --output-dir (default: results beside script).
# Usage: Rscript --vanilla run_models.R [--input-dir PATH] [--output-dir PATH]
# Packages must already exist in R_LIBS / default library. No installation or sourcing.
main <- function() {
  if(.Platform$OS.type=='windows') Sys.setlocale('LC_CTYPE','.UTF-8')
  options(digits=17)
  script <- sub('^--file=','',grep('^--file=',commandArgs(),value=TRUE))
  root <- dirname(normalizePath(script,winslash='/',mustWork=TRUE))
  args <- commandArgs(trailingOnly=TRUE); opt <- list()
  if(length(args)%%2)stop('Use --name value pairs')
  if(length(args))for(i in seq(1,length(args),2)) {
    k<-sub('^--','',args[i]);if(!k%in%c('input-dir','output-dir','only'))stop('Unknown argument')
    opt[[k]]<-args[i+1]
  }
  indir<-if(is.null(opt[['input-dir']]))file.path(root,'inputs') else opt[['input-dir']]
  outdir<-if(is.null(opt[['output-dir']]))file.path(root,'results') else opt[['output-dir']]
  dir.create(outdir,recursive=TRUE,showWarnings=FALSE)
  stopifnot(requireNamespace('getspanel',quietly=TRUE),requireNamespace('gets',quietly=TRUE))
  levels<-read.csv(file.path(indir,'province_levels.csv'),fileEncoding='UTF-8',stringsAsFactors=FALSE)
  specs<-data.frame(spec=c('baseline','alpha_0001','alpha_001','alpha_010','with_iis','no_province_trend','no_energy_intensity','no_gdp_squared'),alpha=c(.05,.001,.01,.10,.05,.05,.05,.05),iis=c(FALSE,FALSE,FALSE,FALSE,TRUE,FALSE,FALSE,FALSE),trend=c(TRUE,TRUE,TRUE,TRUE,TRUE,FALSE,TRUE,TRUE),energy=c(TRUE,TRUE,TRUE,TRUE,TRUE,TRUE,FALSE,TRUE))
  write.csv(specs,file.path(outdir,'specifications.csv'),row.names=FALSE)
  writecsv<-function(x,path)write.csv(x,path,row.names=FALSE,fileEncoding='UTF-8',na='')
  manifest<-list(); counter<-0
  basecontrols<-c('log_gdp_per_capita','log_population','log_industry_structure','log_energy_structure','log_energy_intensity','log_total_gdp_squared')
  for(region in c('central','east','west')) {
    raw<-read.csv(file.path(indir,paste0(region,'.csv')),check.names=FALSE,fileEncoding='UTF-8',stringsAsFactors=FALSE)
    lev<-levels[levels$region==region,];lev<-lev[order(lev$level_order),]
    stopifnot(setequal(raw$province,lev$province),!anyDuplicated(raw[c('province','year')]),!anyNA(raw))
    jobs<-rbind(data.frame(spec=specs$spec,excluded=''),data.frame(spec='leave_one_out',excluded=lev$province))
    if(!is.null(opt[['only']]))jobs<-jobs[jobs$spec==opt[['only']],,drop=FALSE]
    for(j in seq_len(nrow(jobs))) {
      counter<-counter+1; job<-jobs[j,]; config<-if(job$spec=='leave_one_out')specs[1,]else specs[specs$spec==job$spec,]
      id<-if(job$spec=='leave_one_out')paste0('loo_',sprintf('%02d',match(job$excluded,lev$province)))else job$spec
      dest<-file.path(outdir,region,id);dir.create(dest,recursive=TRUE,showWarnings=FALSE)
      logfile<-file(file.path(dest,'run.log'),open='wt',encoding='UTF-8');sink(logfile,split=TRUE);sink(logfile,type='message')
      cat('NEW ANALYSIS',counter,region,job$spec,'excluded:',job$excluded,'\nStart:',format(Sys.time()),'\n')
      d<-raw[raw$province!=job$excluded,,drop=FALSE]
      d$province<-factor(d$province,levels=lev$province[lev$province!=job$excluded]);d$trend<-d$year-1999
      ctr<-basecontrols;if(!config$energy)ctr<-setdiff(ctr,'log_energy_intensity')
      if(job$spec=='no_gdp_squared')ctr<-setdiff(ctr,'log_total_gdp_squared')
      if(config$trend)ctr<-c(ctr,'province:trend')
      form<-as.formula(paste('log_emission_intensity ~',paste(ctr,collapse=' + ')))
      print(form);warnings<-character();t0<-proc.time()[['elapsed']];set.seed(20261120)
      fit<-tryCatch(withCallingHandlers(getspanel::isatpanel(data=d,formula=form,index=c('province','year'),effect='twoways',iis=config$iis,fesis=TRUE,ar=0,t.pval=config$alpha,max.block.size=20,plot=FALSE,print.searchinfo=TRUE),warning=function(w){warnings<<-c(warnings,conditionMessage(w));invokeRestart('muffleWarning')}),error=function(e)e)
      elapsed<-proc.time()[['elapsed']]-t0;failed<-inherits(fit,'error')
      meta<-data.frame(run_id=paste(region,id,sep='/'),region=region,spec=job$spec,excluded_province=job$excluded,rows=nrow(d),provinces=nlevels(d$province),alpha=config$alpha,iis=config$iis,province_trend=config$trend,energy_intensity=config$energy,seed=20261120,elapsed_seconds=elapsed,status=if(failed)'failed'else'success',error=if(failed)conditionMessage(fit)else'',warnings=paste(unique(warnings),collapse=' | '),R_version=R.version.string,getspanel_version=as.character(packageVersion('getspanel')),gets_version=as.character(packageVersion('gets')),formula=paste(deparse(form),collapse=' '))
      if(!failed) {
        r<-fit$isatpanel.result;tab<-data.frame(term=rownames(r$mean.results),r$mean.results,check.names=FALSE)
        st<-tab[grepl('^fesis',tab$term),,drop=FALSE]
        st$province<-sub('\\.[0-9]{4}$','',sub('^fesis','',st$term));st$break_year<-as.integer(sub('.*\\.','',st$term))
        st$direction<-ifelse(st$coef<0,'downward',ifelse(st$coef>0,'upward','zero'));st$reduction_percent<-100*(-expm1(st$coef))
        writecsv(tab,file.path(dest,'coefficients.csv'));writecsv(st,file.path(dest,'steps.csv'))
        writecsv(tab[grepl('^iis',tab$term),,drop=FALSE],file.path(dest,'impulse_indicators.csv'))
        writecsv(data.frame(province=fit$estimateddata$id,year=fit$estimateddata$time,observed=fit$estimateddata$y,fitted=as.numeric(r$mean.fit)),file.path(dest,'fitted.csv'))
        meta$negative_steps<-sum(st$direction=='downward');meta$positive_steps<-sum(st$direction=='upward');meta$impulse_indicators<-sum(grepl('^iis',tab$term))
        saveRDS(fit,file.path(dest,'model.RDS'))
      } else {meta$negative_steps<-NA_integer_;meta$positive_steps<-NA_integer_;meta$impulse_indicators<-NA_integer_;cat('ERROR:',conditionMessage(fit),'\n')}
      writecsv(meta,file.path(dest,'metadata.csv'));capture.output(sessionInfo(),file=file.path(dest,'sessionInfo.txt'))
      hashes<-tools::md5sum(c(file.path(indir,paste0(region,'.csv')),file.path(indir,'province_levels.csv')))
      writecsv(data.frame(input=basename(names(hashes)),md5=unname(hashes)),file.path(dest,'input_hashes.csv'))
      cat('End:',format(Sys.time()),'elapsed:',elapsed,'status:',meta$status,'\n');sink(type='message');sink();close(logfile)
      manifest[[counter]]<-meta;manifest_name<-if(is.null(opt[['only']]))'run_manifest.csv'else paste0('run_manifest_',opt[['only']],'.csv');writecsv(do.call(rbind,manifest),file.path(outdir,manifest_name))
    }
  }
}
main()
